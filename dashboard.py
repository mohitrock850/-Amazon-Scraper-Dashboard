import streamlit as st
import json
from scraping import scrape_products

def load_data(json_file):
    with open(json_file, "r", encoding="utf-8") as f:
        return json.load(f)

def styled_text(label, value):
    return f"<p style='color: white; margin: 4px 0'><strong>{label}</strong> {value}</p>"

def display_product(product):
    st.markdown(f"### {product['Title']}", unsafe_allow_html=True)

    cols = st.columns([1, 3])  # Smaller image, more space for text

    with cols[0]:
        main_image = product.get("MainImage", "")
        if isinstance(main_image, str) and main_image.startswith("http"):
            st.image(main_image, width=120)
        else:
            st.warning("No main image available.")

    with cols[1]:
        st.markdown(styled_text("Price:", f"₹{product.get('Price', 'N/A')}"), unsafe_allow_html=True)
        st.markdown(styled_text("MRP:", f"₹{product.get('MRP', 'N/A')}"), unsafe_allow_html=True)
        st.markdown(styled_text("Discount:", product.get('Discount', 'N/A')), unsafe_allow_html=True)
        st.markdown(styled_text("Average Rating:", f"{product.get('AverageRating')} ({product.get('TotalReviews')} reviews)"), unsafe_allow_html=True)
        st.markdown(styled_text("Rating Text:", product.get('RatingText', 'N/A')), unsafe_allow_html=True)

    # Section helper
    def section(title, content, render_func):
        if content:
            with st.expander(title):
                render_func()

    section("📝 About This Item", product.get("AboutThisItem"), lambda: [
        st.markdown(f"- {item}") for item in product["AboutThisItem"]
    ])

    section("🔄 Variants", product.get("Variants"), lambda: [
        st.markdown(f"[{var['asin']}]({var['url']})") for var in product["Variants"]
    ])

    # ✅ Improved Image Gallery with validation
    gallery_images = [url for url in product.get("FullSizeImageURLs", []) if isinstance(url, str) and url.startswith("http")]
    section("🖼️ Image Gallery", gallery_images, lambda: [
        [row.image(gallery_images[i + j], width=180)
         for j, row in enumerate(st.columns(3))
         if i + j < len(gallery_images)]
        for i in range(0, len(gallery_images), 3)
    ])

    section("🏷️ Manufacturer Images (A+ Content)", product.get("ManufacturerImages"), lambda: [
        st.image(img, width=250) for img in product["ManufacturerImages"] if isinstance(img, str) and img.startswith("http")
    ])

    section("📏 Sizes & Prices", product.get("SizesWithPrices"), lambda: [
        st.markdown(f"- **{sp['Size']}**: {sp['Price']}") for sp in product["SizesWithPrices"]
    ])

    section("⚙️ Technical Details", product.get("TechnicalDetails"), lambda: [
        st.markdown(f"- **{k}:** {v}") for k, v in product["TechnicalDetails"].items()
    ])

    section("📦 Additional Information", product.get("AdditionalInformation"), lambda: [
        st.markdown(f"- **{k}:** {v}") for k, v in product["AdditionalInformation"].items()
    ])

    section("📄 Product Details", product.get("ProductDetails"), lambda: [
        st.markdown(f"- **{k}:** {v}") for k, v in product["ProductDetails"].items()
    ])

    section("🔍 Glance Specifications", product.get("GlanceSpecifications"), lambda: [
        st.markdown(f"- **{k}:** {v}") for k, v in product["GlanceSpecifications"].items()
    ])

    section("⭐ Ratings Breakdown", product.get("RatingsBreakdown"), lambda: [
        st.markdown(f"- **{k}:** {v}") for k, v in product["RatingsBreakdown"].items()
    ])

    # AI Summary Section
    summary = product.get("CustomerReviewSummary", {})
    if summary.get("SummaryText"):
        with st.expander("🧠 AI Summary"):
            st.markdown(f"**Summary:** {summary['SummaryText']}")
            st.markdown(f"**Disclaimer:** {summary.get('Disclaimer', 'N/A')}")
            st.markdown(f"**Key Aspects:** {', '.join(summary.get('KeyAspects', []))}")

def main():
    st.set_page_config(page_title="Amazon Product Dashboard", layout="wide")
    st.markdown("<h1 style='color:white;'>🛒 Amazon Scraper Dashboard</h1>", unsafe_allow_html=True)

    search_query = st.text_input("Enter product search query", "")
    top_n = st.slider("Number of top products to scrape", 1, 10, 3)

    if st.button("Scrape and View Products") and search_query.strip():
        st.info("Scraping in progress... please wait ⏳")
        json_file = scrape_products(search_query, top_n)
        data = load_data(json_file)

        st.success(f"Scraped {len(data)} products for '{search_query}'")

        for i in range(0, len(data), 3):
            row = st.columns(3)
            for j in range(3):
                if i + j < len(data):
                    with row[j]:
                        display_product(data[i + j])
                        st.markdown("<hr>", unsafe_allow_html=True)

    elif not search_query:
        st.warning("Enter a product search term to begin.")

if __name__ == "__main__":
    main()
