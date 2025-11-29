import pandas as pd
import random
import time
from typing import List, Dict, Any

# --- CONFIGURATION ---
NSE_FILE = "nse_Equity.csv"
BSE_FILE = "bse_Equity.csv"
OUTPUT_FILE = "Stock_Sentiment_Analysis_FULL.xlsx"

# Set to None to process all loaded stocks
SAMPLE_SIZE = None 
# Delay in seconds between fetching news for each stock (CRITICAL for real APIs)
API_THROTTLE_DELAY = 1 


# --- PLACEHOLDER FUNCTIONS (MUST BE REPLACED) ---

def get_sector(symbol: str) -> str:
    """
    *** PLACEHOLDER FUNCTION: Connect to a database or financial API for sector data. ***
    Returns a mock sector for demonstration.
    """
    sectors = [
        "Financials", "Information Technology", "Healthcare", 
        "Automobile", "FMCG", "Energy", "Materials", "Industrial"
    ]
    # Simple random assignment for the demo
    return random.choice(sectors)

def analyze_sentiment(news_text: str) -> str:
    """
    *** PLACEHOLDER FUNCTION: Use a robust NLP model (e.g., FinBERT, VADER). ***
    Performs basic keyword matching for a mock sentiment score.
    """
    text_lower = news_text.lower()
    positive_keywords = ["profit", "growth", "buy", "record", "surpassed", "strong"]
    negative_keywords = ["loss", "down", "sell", "missed", "decline", "weak"]
    
    pos_score = sum(text_lower.count(k) for k in positive_keywords)
    neg_score = sum(text_lower.count(k) for k in negative_keywords)
    
    if pos_score > neg_score and pos_score > 0:
        return "Positive"
    elif neg_score > pos_score and neg_score > 0:
        return "Negative"
    else:
        return "Neutral"

def fetch_news_and_sentiment(symbol: str, company_name: str) -> List[Dict[str, Any]]:
    """
    *** PLACEHOLDER FUNCTION: Replace with a call to a Financial News API. ***
    Simulates fetching 3 relevant news articles and analyzing them.
    """
    # In a real environment, you would log progress, but here we keep it quiet for speed.
    # print(f"Fetching news for {symbol} ({company_name})...")
    
    # Simulate news data (replace this with API response)
    dummy_news = [
        {"Title": f"{company_name} reports strong Q{random.randint(1,4)} profit growth.", "Source": "Financial Times", "Date": "2025-10-27"},
        {"Title": f"Analyst maintains '{random.choice(['Buy', 'Sell', 'Hold'])}' rating on {symbol}.", "Source": "Brokerage Firm", "Date": "2025-10-26"},
        {"Title": f"Market concerns over potential tax rise in {company_name}'s sector.", "Source": "Wire Service", "Date": "2025-10-25"},
    ]
    
    analyzed_results = []
    for news in dummy_news:
        sentiment = analyze_sentiment(news["Title"])
        analyzed_results.append({
            "Stock Name": company_name,
            "Symbol": symbol,
            "News Title": news["Title"],
            "Source": news["Source"],
            "Date": news["Date"],
            "Sentiment": sentiment,
        })
    
    # Critical: Simulate API delay to prevent rate limiting
    time.sleep(API_THROTTLE_DELAY) 
    return analyzed_results

# --- MAIN EXECUTION ---

def load_and_combine_stocks() -> pd.DataFrame:
    """
    Loads, cleans, and combines stock data from NSE and BSE files.
    """
    try:
        # Load NSE data
        df_nse = pd.read_csv(NSE_FILE)
        df_nse = df_nse.loc[:, ['SYMBOL', 'NAME OF COMPANY']]
        df_nse.columns = ['Symbol', 'Name']
        df_nse['Exchange'] = 'NSE'
        
        # Load BSE data
        df_bse = pd.read_csv(BSE_FILE, encoding='latin1', header=0)
        df_bse = df_bse.loc[:, ['Security Id', 'Issuer Name']]
        df_bse.columns = ['Symbol', 'Name']
        df_bse['Exchange'] = 'BSE'
        
        # Combine and deduplicate
        df_combined = pd.concat([df_nse, df_bse]).drop_duplicates(subset=['Symbol', 'Name']).reset_index(drop=True)
        print(f"✅ Loaded and combined {len(df_combined)} unique stocks.")
        return df_combined

    except Exception as e:
        print(f"❌ Error loading stock files: {e}")
        return pd.DataFrame() # Return empty DataFrame on failure

def run_analysis():
    """
    The main analysis loop that fetches data, runs sentiment, and saves to Excel.
    """
    print("--- Starting Full Stock News and Sentiment Analysis Framework ---")
    
    # 1. LOAD DATA
    df_combined = load_and_combine_stocks()
    if df_combined.empty:
        return

    df_to_process = df_combined
    
    if SAMPLE_SIZE is not None and len(df_combined) > SAMPLE_SIZE:
        df_to_process = df_combined.sample(SAMPLE_SIZE)
        print(f"⚠️ Warning: Running a sample of {SAMPLE_SIZE} stocks (change SAMPLE_SIZE=None for full run).")
    elif SAMPLE_SIZE is None:
        print("✅ Running full analysis on all stocks.")


    # 2. PERFORM ANALYSIS AND AGGREGATION
    
    all_news_data = [] # List to hold detailed news results
    sector_summary = {} # Dictionary to hold sector-wise analysis
    
    total_stocks = len(df_to_process)
    
    # Sentiment mapping for numerical aggregation
    sentiment_map = {"Positive": 1, "Negative": -1, "Neutral": 0}

    for index, row in df_to_process.iterrows():
        symbol = row['Symbol']
        name = row['Name']
        exchange = row['Exchange']
        
        # Progress indicator
        if (index + 1) % 100 == 0 or (index + 1) == total_stocks:
             print(f"Processing stock {index + 1}/{total_stocks}...")
        
        # Get Sector (Placeholder)
        sector = get_sector(symbol)
        
        # Fetch News and Sentiment (Placeholder - REPLACE WITH REAL API)
        stock_news = fetch_news_and_sentiment(symbol, name)
        
        # Process and Aggregate
        for news_item in stock_news:
            news_item['Sector'] = sector
            news_item['Exchange'] = exchange
            all_news_data.append(news_item)
            
            # Update Sector Summary
            score = sentiment_map.get(news_item['Sentiment'], 0)
            
            if sector not in sector_summary:
                sector_summary[sector] = {"Total Score": 0, "News Count": 0}
            
            sector_summary[sector]["Total Score"] += score
            sector_summary[sector]["News Count"] += 1

    # 3. FINALIZE SECTOR ANALYSIS
    
    final_sector_df = pd.DataFrame.from_dict(sector_summary, orient='index').reset_index().rename(columns={'index': 'Sector'})
    
    if 'News Count' in final_sector_df.columns and not final_sector_df.empty:
        # Calculate Average Sentiment Score
        final_sector_df['Average Sentiment Score'] = final_sector_df['Total Score'] / final_sector_df['News Count']
        
        def classify_overall_sentiment(score):
            if score > 0.5:
                return "Strongly Positive"
            elif score > 0.1:
                return "Positive"
            elif score < -0.5:
                return "Strongly Negative"
            elif score < -0.1:
                return "Negative"
            else:
                return "Neutral"
                
        final_sector_df['Overall Sector Sentiment'] = final_sector_df['Average Sentiment Score'].apply(classify_overall_sentiment)
        
        # Final columns and sort
        final_sector_df = final_sector_df.loc[:, ['Sector', 'News Count', 'Average Sentiment Score', 'Overall Sector Sentiment']]
        final_sector_df = final_sector_df.sort_values(by='Average Sentiment Score', ascending=False)
    else:
        print("❌ No news data was collected to generate a sector summary.")
        final_sector_df = pd.DataFrame()


    # 4. SAVE TO EXCEL (.xlsx)
    
    print(f"\n--- Saving results to {OUTPUT_FILE} ---")
    
    df_detailed_news = pd.DataFrame(all_news_data)
    
    try:
        # Use ExcelWriter for multiple sheets
        with pd.ExcelWriter(OUTPUT_FILE, engine='xlsxwriter') as writer:
            # Sheet 1: Detailed News and Sentiment
            df_detailed_news.to_excel(writer, sheet_name='Detailed News & Sentiment', index=False)
            
            # Sheet 2: Sector-wise Analysis
            if not final_sector_df.empty:
                final_sector_df.to_excel(writer, sheet_name='Sector Analysis', index=False)
            
        print(f"✅ Successfully saved detailed report and sector analysis to {OUTPUT_FILE}.")
        print("\n--- Process Complete ---")

    except Exception as e:
        print(f"❌ An error occurred while saving the Excel file: {e}")

if __name__ == "__main__":
    run_analysis()