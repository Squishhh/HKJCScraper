import csv
import sys
import requests
from bs4 import BeautifulSoup

def scrape_table_to_csv(html_content, output_file='output.csv'):
    """
    Scrapes table data from HTML content and saves it to a CSV file.
    
    Args:
        html_content (str): HTML content containing the table
        output_file (str): Output CSV filename (default: 'output.csv')
    """
    soup = BeautifulSoup(html_content, 'html.parser')
    
    # Find the table
    table = soup.find('table', class_='bigborder')
    
    if not table:
        print("No table found in the HTML content")
        return
    
    # Extract headers from hsubheader class
    headers = []
    header_row = table.find('tr')
    if header_row:
        header_cells = header_row.find_all('td', class_='hsubheader')
        for cell in header_cells:
            # Get text and clean it (remove extra whitespace, newlines)
            header_text = cell.get_text(strip=True)
            
            # Special handling for RC/Track/Course column
            if header_text == 'RC/Track/Course':
                headers.extend(['Racecourse', 'Track', 'Course'])
            elif header_text == 'VideoReplay':
                continue
            else:
                headers.append(header_text)
    
    if not headers:
        print("No headers found")
        return
    
    # Extract data rows
    data_rows = []
    all_rows = table.find_all('tr')
    
    for row in all_rows:
        # Skip header row
        if row.find('td', class_='hsubheader'):
            continue
        
        # Skip season header rows (they have bgcolor and htable_bold_text class)
        if row.get('bgcolor') and row.find('td', class_='htable_bold_text'):
            continue
        
        # Extract data cells
        data_cells = row.find_all('td', class_='htable_eng_text')
        
        if data_cells and len(data_cells) > 0:
            row_data = []
            for idx, cell in enumerate(data_cells):
                # Get text content, stripping whitespace
                cell_text = cell.get_text(strip=True)
                
                # Remove quotation marks
                cell_text = cell_text.replace('"', '').replace("'", '')
                
                # Special handling for 4th column (index 3) - RC/Track/Course
                if idx == 3:
                    # Split by '/' and handle different formats
                    parts = [part.strip() for part in cell_text.split('/')]
                    
                    # Ensure we always have 3 parts
                    if len(parts) == 1:
                        # Only racecourse provided
                        row_data.extend([parts[0], '', ''])
                    elif len(parts) == 2:
                        # Racecourse and track provided
                        row_data.extend([parts[0], parts[1], ''])
                    elif len(parts) >= 3:
                        # All three provided
                        row_data.extend([parts[0], parts[1], parts[2]])
                    else:
                        # Empty cell
                        row_data.extend(['', '', ''])
                else:
                    row_data.append(cell_text)
            
            # Only add if we have data
            if row_data:
                data_rows.append(row_data)
    
    # Write to CSV
    with open(output_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        
        # Write headers
        writer.writerow(headers)
        
        # Write data rows
        writer.writerows(data_rows)
    
    print(f"Data saved to {output_file}")
    print(f"Headers: {len(headers)}")
    print(f"Data rows: {len(data_rows)}")


def scrape_horse_data(url, horse_name):
    """
    Scrapes horse racing data from a URL and saves it to a CSV file.
    
    Args:
        url (str): URL of the webpage containing the horse data
        horse_name (str): Name of the horse (used for output filename)
    """
    try:
        print(f"Fetching data from {url}...")
        response = requests.get(url)
        response.raise_for_status()  # Raise error for bad status codes
        
        # Create output filename from horse name
        # Replace spaces and special characters with underscores
        safe_filename = "".join(c if c.isalnum() or c in (' ', '-', '_') else '_' for c in horse_name)
        safe_filename = safe_filename.replace(' ', '_')
        output_file = f"{safe_filename}.csv"
        
        # Scrape and save data
        scrape_table_to_csv(response.text, output_file)
        
    except requests.exceptions.RequestException as e:
        print(f"Error fetching URL: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"Error processing data: {e}")
        sys.exit(1)


# Example usage
if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python script.py <URL> <horse_name>")
        print("Example: python script.py 'https://example.com/horse' 'Racing Champion'")
        sys.exit(1)
    
    url = sys.argv[1]
    horse_name = sys.argv[2]
    
    scrape_horse_data(url, horse_name)
