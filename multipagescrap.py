import requests
from bs4 import BeautifulSoup
import csv
from datetime import datetime
import time
import json
from urllib.parse import urljoin, urlparse, parse_qs, urlencode

BASE_URL = "https://garuda.kemdikbud.go.id"
SEARCH_URL = "/documents?q=algoritma+keamanan"
MAX_PAGES = 40
DELAY = 3

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}

def get_text(element):
    return element.get_text(strip=True) if element else ""

def get_full_abstract(article):
    try:
        abstract_div = article.find('div', class_='abstract-article')
        if abstract_div:
            return abstract_div.get_text(separator=" ", strip=True)
        return "Abstrak tidak tersedia"
    except:
        return "Error mengambil abstrak"

def extract_document_id(url):
    """Extract document ID from detail URL"""
    try:
        parts = url.split('/')
        return parts[-1] if parts else ""
    except:
        return ""

def process_article(article, doc_counter):
    try:
        # Initialize data structure with all required fields in the exact order
        data = {
            'id': f"{doc_counter:03d}",  # Format as 001, 002, etc.
            'Judul': "",
            'Penulis': "",
            'Jurnal': "",
            'algoritma': "",
            'tipe_data': "",
            'kelebihan': "",
            'kekurangan': "",
            'Penerbit': "",
            'Abstrak': "",
            'Link Detail': "",
            'Link Download': "",
            'Link Sumber Asli': "",
            'Link Google Scholar': ""
        }

        # Extract basic information
        data['Judul'] = get_text(article.find('a', class_='title-article'))
        data['Penulis'] = get_text(article.find('a', class_='author-article'))
        data['Jurnal'] = get_text(article.find('xmp', class_='subtitle-article'))
        data['Abstrak'] = get_full_abstract(article)

        # Extract publisher
        publisher_tag = article.find('i', string='Publisher : ')
        if publisher_tag:
            data['Penerbit'] = get_text(publisher_tag.find_next('xmp'))

        # Extract links
        title_link = article.find('a', class_='title-article')
        if title_link and 'href' in title_link.attrs:
            data['Link Detail'] = urljoin(BASE_URL, title_link['href'])

        action_section = article.find('p', class_='action-article')
        if action_section:
            for link in action_section.find_all('a'):
                href = link.get('href', '')
                if 'download' in href:
                    data['Link Download'] = href
                elif 'view' in href:
                    data['Link Sumber Asli'] = href
                elif 'scholar.google.com' in href:
                    data['Link Google Scholar'] = href

        return data
    except Exception as e:
        print(f"Error processing article: {e}")
        return None

def get_next_page_url(soup, current_url):
    """Fungsi khusus untuk pagination Garuda Kemdikbud"""
    try:
        # Cari div pagination
        pagination_div = soup.find('div', class_='page-column')
        if not pagination_div:
            return None
            
        # Cari tombol aktif (orange)
        active_button = pagination_div.find('a', class_='orange')
        if not active_button:
            return None
            
        # Cari tombol berikutnya setelah tombol aktif
        next_button = active_button.find_next_sibling('a', class_='ui mini icon button')
        
        # Jika tidak ada, mungkin kita di halaman terakhir
        if not next_button:
            return None
            
        # Jika tombol berikutnya adalah tombol "last page" (double right)
        if 'angle double right' in str(next_button):
            return None
            
        # Bangun URL berikutnya
        parsed = urlparse(current_url)
        base_params = parse_qs(parsed.query)
        
        # Dapatkan parameter dari href tombol next
        next_params = parse_qs(urlparse(next_button['href']).query)
        base_params['page'] = next_params['page']
        
        # Bangun URL baru
        new_query = urlencode(base_params, doseq=True)
        return f"{parsed.scheme}://{parsed.netloc}{parsed.path}?{new_query}"
        
    except Exception as e:
        print(f"Error finding next page: {e}")
        return None

def scrape_garuda():
    all_data = []
    current_url = urljoin(BASE_URL, SEARCH_URL)
    page_count = 0
    doc_counter = 1  # Counter starts at 1 for 001
    
    try:
        while current_url and page_count < MAX_PAGES:
            page_count += 1
            print(f"\nMemproses halaman {page_count} - {current_url}")
            
            try:
                response = requests.get(current_url, headers=headers)
                response.raise_for_status()
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # Scrape artikel
                articles = soup.find_all('div', class_='article-item')
                if not articles:
                    print("Tidak menemukan artikel di halaman ini")
                    break
                    
                for article in articles:
                    article_data = process_article(article, doc_counter)
                    if article_data:
                        all_data.append(article_data)
                        doc_counter += 1  # Increment counter for next document
                
                # Cari halaman berikutnya
                next_url = get_next_page_url(soup, current_url)
                if not next_url:
                    print("Tidak menemukan halaman berikutnya - mungkin sudah di halaman terakhir")
                    break
                
                current_url = next_url
                time.sleep(DELAY)
                
            except requests.exceptions.RequestException as e:
                print(f"Request error: {e}")
                break
            except Exception as e:
                print(f"Error processing page: {e}")
                break
        
        if all_data:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            base_filename = f"garuda_algoritma_keamanan_{timestamp}"

            # Field order
            fieldnames = [
                'id',
                'Judul',
                'Penulis',
                'Jurnal',
                'algoritma',
                'tipe_data',
                'kelebihan',
                'kekurangan',
                'Penerbit',
                'Abstrak',
                'Link Detail',
                'Link Download',
                'Link Sumber Asli',
                'Link Google Scholar'
            ]

            # 1. Simpan ke CSV (dengan tanda kutip)
            csv_filename = base_filename + ".csv"
            with open(csv_filename, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames, quoting=csv.QUOTE_ALL)
                writer.writeheader()
                writer.writerows(all_data)

            # 2. Simpan ke JSON
            json_filename = base_filename + ".json"
            with open(json_filename, 'w', encoding='utf-8') as jsonfile:
                json.dump(all_data, jsonfile, ensure_ascii=False, indent=4)

            print(f"\n✅ Scraping selesai!")
            print(f"📄 CSV: {csv_filename}")
            print(f"🗂️ JSON: {json_filename}")
            print(f"📚 Total dokumen: {len(all_data)} dari {page_count} halaman")
        else:
            print("Tidak ada data yang ditemukan")
            
    except KeyboardInterrupt:
        print("\nProses dihentikan oleh user")

if __name__ == "__main__":
    scrape_garuda()