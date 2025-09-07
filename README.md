🛒 Amazon Scraper Dashboard

A Streamlit web app that scrapes product details from Amazon.in using Selenium and displays them in an interactive dashboard.

![Dashboard Interface](docs/dashboard.png)

⚠️ Disclaimer: This project is for educational purposes only. Amazon’s Terms of Service prohibit large-scale scraping without permission. Please use responsibly.

✨ Features

🔍 Search any product on Amazon.in

- **Dynamic Web Scraping:** Uses Selenium to control a web browser, allowing it to scrape data from dynamic, JavaScript-heavy websites.
- **Resilient Logic:** Implements a fallback system that tries multiple CSS selectors to find data, making the scraper more robust against minor website layout changes.
- **Comprehensive Data Extraction:** Scrapes a wide range of product details, including:
  - Title & Main Image
  - Price, MRP, and Discount
  - Ratings & Total Reviews
  - "About this item" bullet points
  - Technical Specifications & Additional Info Tables
- **Data Export:** Saves all scraped information neatly into a JSON file.
- **Interactive Dashboard:** A user-friendly web interface built with Streamlit to trigger the scraper and visualize the results.

---

Example: AC

## 📸 Screenshots

#### Scraped Product Results
![Scraped Product Results](docs/results.png)

#### In-depth Product Details
![In-depth Product Details](docs/results_indepth.png)




🛠️ Tech Stack

Python 3.8+
Selenium + webdriver-manager → Scraping Amazon product pages
Streamlit → Interactive dashboard
JSON → Data storage

⚙️ Installation & Setup
1️⃣ Clone this repository
git clone https://github.com/your-username/amazon-scraper-dashboard.git
cd amazon-scraper-dashboard

2️⃣ Create a virtual environment (optional but recommended)
python -m venv venv
venv\Scripts\activate   # On Windows
source venv/bin/activate # On Linux/Mac

3️⃣ Install dependencies
pip install -r requirements.txt

4️⃣ Run the app
streamlit run dashboard.py

🚀 Usage

Enter a product name (e.g., iPhone 14) in the search bar.

Select how many top products you want to scrape.

Click Scrape and View Products.

Browse products in the dashboard with expandable sections and images.

Scraped data will be saved in the /data folder as JSON.

📂 Project Structure
AMAZON_SCRAPER_DASHBOARD/
│── data/                # JSON files with scraped product data
│── dashboard.py         # Streamlit app for dashboard visualization
│── scraping.py          # Selenium-based web scraper
│── requirements.txt     # Project dependencies
│── README.md            # Project documentation

🧑‍💻 Author

👤 Mohit

GitHub: [mohitrock850](https://github.com/mohitrock850)

LinkedIn: (https://www.linkedin.com/in/mohit-0a20b01b1/)