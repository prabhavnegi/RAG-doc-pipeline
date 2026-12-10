import requests
import os
import time
from dotenv import load_dotenv

load_dotenv()
header_name = os.getenv("HEADER_NAME")
header_mail = os.getenv("HEADER_MAIL")


headers = { "User-Agent": f"{header_name} {header_mail}" }
rate_time_limit = 0.2

bronze_folder = "data/bronze"
os.makedirs(bronze_folder, exist_ok=True)

def get_latest_10k_url(cik:str) -> str:
    
    url = f"https://data.sec.gov/submissions/CIK{cik}.json"
    print(f"Fetching latest 10-K URL for CIK: {cik}")

    response = requests.get(url, headers=headers)
    response.raise_for_status()

    data = response.json()
    forms = data["filings"]["recent"]["form"]
    idx = forms.index("10-K")
    accession_number = data["filings"]["recent"]["accessionNumber"][idx]
    primary_doc = data["filings"]["recent"]["primaryDocument"][idx]
    file_url = f"https://www.sec.gov/Archives/edgar/data/{cik}/{accession_number.replace('-', '')}/{primary_doc}"
    print(f"Latest 10-K URL: {file_url}")

    return file_url


def download_file(url: str, cik: str) -> str:

    print(f"Downloading file from {url}")
    filename = f"{cik}_10k.html"
    file_path = os.path.join(bronze_folder, filename)

    if os.path.exists(file_path):
        print(f"File {file_path} already exists. Skipping download.")
        return file_path

    response = requests.get(url, headers=headers)
    response.raise_for_status()

    with open(file_path, "wb") as f:
        f.write(response.content)
    print(f"File downloaded and saved to {file_path}")
    
    return file_path

def extractor() :
    company_cik = ["0000320193", "0000789019", "0001652044", "0001067983", "0000051143"] #CIKs for Apple, Microsoft, Tesla, Amazon, and Google
    files_path = []
    for cik in company_cik:
        try:
            url = get_latest_10k_url(cik)
            time.sleep(rate_time_limit)
            file_path = download_file(url, cik)
            files_path.append(file_path)
            time.sleep(rate_time_limit)
        except Exception as e:
            print(f"Error processing CIK {cik}: {e}")

    return files_path


if __name__ == "__main__":
    extractor()
