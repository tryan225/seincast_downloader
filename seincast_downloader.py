#!/usr/bin/env python3
"""
Seincast Podcast Downloader

This script crawls the Seincast podcast website and downloads all available episodes.
It scrapes monthly archive pages to find episode information and download links.
"""

import requests
from bs4 import BeautifulSoup
import os
import re
import time
import urllib.parse
from datetime import datetime
import json
from pathlib import Path
import logging

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('seincast_download.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class SeincastDownloader:
    def __init__(self, base_url="https://seincast.libsyn.com", download_dir="seincast_episodes", dry_run=False):
        self.base_url = base_url
        self.download_dir = Path(download_dir)
        self.download_dir.mkdir(exist_ok=True)
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        self.episodes_data = []
        self.dry_run = dry_run
        
    def get_available_months(self):
        """Get all available months/years from the main page"""
        logger.info("Fetching available months from main page...")
        
        try:
            response = self.session.get(self.base_url)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find all archive links
            archive_links = []
            
            # Look for links in the archives section
            for link in soup.find_all('a', href=True):
                href = link['href']
                # Match pattern like /webpage/2014/07
                match = re.search(r'/webpage/(\d{4})/(\d{2})', href)
                if match:
                    year, month = match.groups()
                    archive_links.append({
                        'year': int(year),
                        'month': int(month),
                        'url': urllib.parse.urljoin(self.base_url, href)
                    })
            
            # Sort by year and month
            archive_links.sort(key=lambda x: (x['year'], x['month']))
            logger.info(f"Found {len(archive_links)} archive months")
            return archive_links
            
        except Exception as e:
            logger.error(f"Error fetching available months: {e}")
            return []
    
    def scrape_month_episodes(self, month_url):
        """Scrape episodes from a specific month page"""
        logger.info(f"Scraping episodes from: {month_url}")
        
        try:
            response = self.session.get(month_url)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')
            
            episodes = []
            
            # Find all tables and look for the one with episode data
            all_tables = soup.find_all('table')
            logger.info(f"Found {len(all_tables)} tables on page")
            
            # Look for the table that contains episode data (usually the second table)
            for i, table in enumerate(all_tables):
                rows = table.find_all('tr')
                logger.info(f"Table {i}: {len(rows)} rows")
                
                # Check if this table has episode-like content
                episode_rows = []
                for row in rows:
                    row_text = row.get_text(strip=True)
                    if 'Seincast' in row_text and len(row_text) > 100:
                        episode_rows.append(row)
                
                if episode_rows:
                    logger.info(f"Table {i} contains {len(episode_rows)} episode rows")
                    for row in episode_rows:
                        episode_data = self.parse_episode_row(row)
                        if episode_data:
                            episodes.append(episode_data)
                            logger.info(f"Successfully parsed: {episode_data['title']}")
                    break  # Found episodes, no need to check other tables
            
            logger.info(f"Found {len(episodes)} episodes in this month")
            return episodes
            
        except Exception as e:
            logger.error(f"Error scraping month {month_url}: {e}")
            return []
    
    def parse_episode_row(self, row):
        """Parse a single episode row from the syndication table"""
        try:
            # Get all links in the row
            links = row.find_all('a', href=True)
            
            episode_link = None
            mp3_link = None
            
            # Find the episode link and MP3 link
            for link in links:
                href = link.get('href', '')
                text = link.get_text(strip=True)
                
                # Look for episode page link (contains 'seincast' but not 'mp3')
                if 'seincast' in href.lower() and 'mp3' not in href.lower() and text:
                    episode_link = link
                
                # Look for MP3 download link
                if '.mp3' in href.lower():
                    mp3_link = link
            
            if not episode_link or not mp3_link:
                logger.warning(f"Missing links in row: episode_link={episode_link is not None}, mp3_link={mp3_link is not None}")
                return None
            
            episode_url = episode_link.get('href')
            episode_title = episode_link.get_text(strip=True)
            mp3_url = mp3_link.get('href')
            
            # Extract the original filename from the MP3 URL
            original_filename = mp3_url.split('/')[-1].split('?')[0]  # Remove query parameters
            
            # Skip Twitter.mp3 files
            if original_filename.lower() in ['twitter.mp3', 'twitter']:
                logger.info(f"Skipping Twitter file: {original_filename}")
                return None
            
            # Extract title from filename instead of link text (more reliable)
            # Convert filename to a readable title
            title_from_filename = original_filename.replace('.mp3', '')
            # Handle different filename formats
            if '_' in title_from_filename:
                title_from_filename = title_from_filename.replace('_', ' ')
            # Clean up extra spaces and dashes
            title_from_filename = re.sub(r'\s+', ' ', title_from_filename).strip()
            
            # Extract episode number from filename (more reliable than title)
            episode_number = None
            number_match = re.search(r'Seincast\s*(\d+)', original_filename)
            if number_match:
                episode_number = int(number_match.group(1))
            
            # Extract date from the row text
            row_text = row.get_text()
            date_match = re.search(r'(\w+),\s*(\d+)\s+(\w+)\s+(\d{4})', row_text)
            episode_date = None
            if date_match:
                try:
                    date_str = f"{date_match.group(2)} {date_match.group(3)} {date_match.group(4)}"
                    episode_date = datetime.strptime(date_str, '%d %B %Y').strftime('%Y-%m-%d')
                except:
                    pass
            
            return {
                'title': title_from_filename,  # Use title derived from filename
                'episode_number': episode_number,
                'episode_url': urllib.parse.urljoin(self.base_url, episode_url),
                'mp3_url': mp3_url,
                'date': episode_date,
                'filename': original_filename  # Use original filename from website
            }
            
        except Exception as e:
            logger.error(f"Error parsing episode row: {e}")
            return None
    
    def generate_filename(self, title, episode_number):
        """Generate a safe filename for the episode"""
        # Clean the title
        safe_title = re.sub(r'[^\w\s-]', '', title)
        safe_title = re.sub(r'[-\s]+', '_', safe_title)
        
        if episode_number:
            return f"Seincast_{episode_number:03d}_{safe_title}.mp3"
        else:
            return f"{safe_title}.mp3"
    
    def download_episode(self, episode_data):
        """Download a single episode"""
        filename = episode_data['filename']
        
        # Skip Twitter files (additional safety check)
        if filename.lower() in ['twitter.mp3', 'twitter']:
            logger.info(f"Skipping Twitter file: {filename}")
            return True
            
        filepath = self.download_dir / filename
        
        # Skip if already downloaded
        if filepath.exists():
            logger.info(f"Already exists: {filename}")
            return True
        
        try:
            logger.info(f"Downloading: {episode_data['title']}")
            
            # Get the MP3 URL
            mp3_url = episode_data['mp3_url']
            
            # Handle relative URLs
            if mp3_url.startswith('/'):
                mp3_url = urllib.parse.urljoin(self.base_url, mp3_url)
            
            # Download the file
            response = self.session.get(mp3_url, stream=True)
            response.raise_for_status()
            
            # Check if it's actually an MP3 file
            content_type = response.headers.get('content-type', '')
            if 'audio' not in content_type and not mp3_url.endswith('.mp3'):
                logger.warning(f"Unexpected content type for {filename}: {content_type}")
            
            # Write the file
            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
            
            logger.info(f"Downloaded: {filename}")
            return True
            
        except Exception as e:
            logger.error(f"Error downloading {episode_data['title']}: {e}")
            return False
    
    def save_episodes_data(self):
        """Save episodes data to JSON file"""
        data_file = self.download_dir / 'episodes_data.json'
        with open(data_file, 'w') as f:
            json.dump(self.episodes_data, f, indent=2)
        logger.info(f"Saved episodes data to {data_file}")
    
    def run(self):
        """Main method to run the downloader"""
        if self.dry_run:
            logger.info("Starting Seincast downloader in DRY RUN mode...")
        else:
            logger.info("Starting Seincast downloader...")
        
        # Get all available months
        months = self.get_available_months()
        if not months:
            logger.error("No archive months found!")
            return
        
        # Scrape episodes from each month
        for month in months:
            logger.info(f"Processing {month['year']}-{month['month']:02d}")
            episodes = self.scrape_month_episodes(month['url'])
            self.episodes_data.extend(episodes)
            
            # Small delay to be respectful
            time.sleep(1)
        
        # Save episodes data
        self.save_episodes_data()
        
        if self.dry_run:
            logger.info(f"DRY RUN complete! Found {len(self.episodes_data)} episodes.")
            logger.info("Episodes data saved to episodes_data.json")
            logger.info("Run without --dry-run to actually download the episodes.")
            return
        
        # Download all episodes
        logger.info(f"Starting download of {len(self.episodes_data)} episodes...")
        successful_downloads = 0
        
        for i, episode in enumerate(self.episodes_data, 1):
            logger.info(f"Progress: {i}/{len(self.episodes_data)}")
            if self.download_episode(episode):
                successful_downloads += 1
            
            # Small delay between downloads
            time.sleep(2)
        
        logger.info(f"Download complete! {successful_downloads}/{len(self.episodes_data)} episodes downloaded successfully")

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Download Seincast podcast episodes')
    parser.add_argument('--dry-run', action='store_true', 
                       help='Catalog episodes without downloading them')
    parser.add_argument('--download-dir', default='seincast_episodes',
                       help='Directory to save downloaded episodes (default: seincast_episodes)')
    
    args = parser.parse_args()
    
    downloader = SeincastDownloader(download_dir=args.download_dir, dry_run=args.dry_run)
    downloader.run()

if __name__ == "__main__":
    main()
