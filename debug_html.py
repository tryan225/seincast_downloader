#!/usr/bin/env python3
"""
Debug script to examine the HTML structure of Seincast pages
"""

import requests
from bs4 import BeautifulSoup
import re

def debug_page(url):
    """Debug a single page to see its structure"""
    print(f"Debugging: {url}")
    
    session = requests.Session()
    session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    })
    
    try:
        response = session.get(url)
        response.raise_for_status()
        soup = BeautifulSoup(response.content, 'html.parser')
        
        print(f"Page title: {soup.title.string if soup.title else 'No title'}")
        
        # Look for all tables
        tables = soup.find_all('table')
        print(f"Found {len(tables)} tables")
        
        for i, table in enumerate(tables):
            print(f"\nTable {i}:")
            print(f"  Classes: {table.get('class', [])}")
            print(f"  ID: {table.get('id', 'None')}")
            
            rows = table.find_all('tr')
            print(f"  Rows: {len(rows)}")
            
            # Show first few rows
            for j, row in enumerate(rows[:3]):
                row_text = row.get_text(strip=True)
                if row_text:
                    print(f"    Row {j}: {row_text[:100]}...")
        
        # Look for any links that might be episodes
        all_links = soup.find_all('a', href=True)
        episode_links = []
        
        for link in all_links:
            href = link.get('href', '')
            text = link.get_text(strip=True)
            if 'seincast' in href.lower() or 'seincast' in text.lower():
                episode_links.append((text, href))
        
        print(f"\nFound {len(episode_links)} potential episode links:")
        for text, href in episode_links[:10]:  # Show first 10
            print(f"  {text} -> {href}")
        
        # Look for MP3 links
        mp3_links = []
        for link in all_links:
            href = link.get('href', '')
            if '.mp3' in href.lower():
                mp3_links.append(href)
        
        print(f"\nFound {len(mp3_links)} MP3 links:")
        for mp3_link in mp3_links[:5]:  # Show first 5
            print(f"  {mp3_link}")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    # Test with July 2014 page
    debug_page("https://seincast.libsyn.com/webpage/2014/07")
