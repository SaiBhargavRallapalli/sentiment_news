import pandas as pd
import random
import time
from typing import List, Dict, Any

# --- CONFIGURATION ---
NSE_FILE = "nse_equity.csv"
BSE_FILE = "bse_Equity.csv"
OUTPUT_FILE = "Stock_Sentiment_Analysis.xlsx"
# Set SAMPLE_SIZE to a manageable number for testing (e.g., 10)
# For a full run, change this to None to process all stocks.
SAMPLE_SIZE = 10 

# --- PLACEHOLDER FUNCTIONS (MOCK API/NLP/DATA CALLS) ---

def get_sector(symbol: str) -> str:
    """
    ***PLACEHOLDER FUNCTION***
    In a real project, this function would connect to a database or a financial 
    API (like a stock screener or fundamental data API) to look up the sector 
    based on the stock symbol/ISIN.
    """
    sectors = [
        "Financials", "Information Technology", "Healthcare", 
        "Automobile", "FMCG", "Energy", "Materials"
    ]
    # Simple random assignment for the demo
    return random.choice(sectors)

def analyze_sentiment(news_text: str) -> str:
    """
    ***PLACEHOLDER FUNCTION***
    In a real project, this function would use an NLP library (like NLTK's VADER 
    or a dedicated Hugging Face finance model) to analyze the text and return 
    a classified sentiment (Positive, Negative, Neutral).
    """
    if "profit" in news_text or "growth" in news_text or "buy" in news_text:
        return "Positive"
    if "loss" in news_text or "down" in news_text or "sell" in news_text:
        return "Negative"
    return "Neutral"

def fetch_news_and_sentiment(symbol: str, company_name: str) -> List[Dict[str, Any]]:
    """
    ***PLACEHOLDER FUNCTION FOR NEWS API CALLS***
    In a real project, this function would:
    1. Construct a query (e.g., f"{company_name} financial news yahoo").
    2. Call a robust Financial News API (e.g., from Yahoo Finance, Google News, or a paid vendor).
    3. Return a list of news articles with their analysis.
    
    Here, we simulate results for a single stock.
    """
    print(f"Fetching news for {symbol} ({company_name})...")
    
    # Simulate news data
    dummy_news = [
        {"Title": f"{company_name} reports strong Q2 profit and revenue growth.", "Source": "Financial News Outlet", "Date": "2025-10-27"},
        {"Title": f"Analyst upgrades {symbol} to 'Buy' with a higher price target.", "Source": "Brokerage Firm", "Date": "2025-10-26"},
        {"Title": f"Company's new investment plan is progressing well.", "Source": "Press Release", "Date": "2025-10-25"},
    ]
    
    analyzed_results = []
    for news in dummy_news:
        sentiment = analyze_sentiment(news["Title"].lower())
        analyzed_results.append({
            "Stock Name": company_name,
            "Symbol": symbol,
            "News Title": news["Title"],
            "Source": news["Source"],
            "Date": news["Date"],
            "Sentiment": sentiment,
        })
    
    # Simulate a delay for API throttling
    # time.sleep(0.5) 
    return analyzed_results

# --- MAIN EXECUTION ---

def run_analysis():
    """
    Loads stock data, performs the analysis, and saves the results.
    """
    print("--- Starting Stock News and Sentiment Analysis ---")
    
    # 1. LOAD AND CLEAN DATA
    
    try:
        # Load NSE data
        df_nse = pd.read_csv(NSE_FILE)
        df_nse = df_nse.rename(columns={'SYMBOL': 'Symbol', 'NAME OF COMPANY': 'Name'}).loc[:, ['Symbol', 'Name']]
        df_nse['Exchange'] = 'NSE'
        
        # Load BSE data (assuming the issue with the multi-index from initial inspection is resolved by specifying header=0 and using the correct columns)
        df_bse = pd.read_csv(BSE_FILE, encoding='latin1', header=0)
        # Select the 'Security Id' (TICKER) and 'Issuer Name' (Company Name)
        df_bse = df_bse.rename(columns={'Security Id': 'Symbol', 'Issuer Name': 'Name'}).loc[:, ['Symbol', 'Name']]
        df_bse['Exchange'] = 'BSE'
        
        # Combine the lists
        df_combined = pd.concat([df_nse, df_bse]).drop_duplicates(subset=['Symbol', 'Name']).reset_index(drop=True)
        print(f"Total unique stocks loaded: {len(df_combined)}")

    except Exception as e:
        print(f"Error loading or combining stock files: {e}")
        return

    # 2. SELECT SAMPLE (for a real run, skip this step)
    if SAMPLE_SIZE is not None and len(df_combined) > SAMPLE_SIZE:
        df_sample = df_combined.sample(SAMPLE_SIZE)
        print(f"Analyzing a sample of {SAMPLE_SIZE} stocks...")
    else:
        df_sample = df_combined
        print(f"Analyzing all {len(df_sample)} stocks...")


    # 3. PERFORM ANALYSIS AND AGGREGATION
    
    # List to hold detailed news results
    all_news_data = []
    # Dictionary to hold sector-wise analysis
    sector_summary = {}

    for index, row in df_sample.iterrows():
        symbol = row['Symbol']
        name = row['Name']
        exchange = row['Exchange']

        # Get Sector (Real API/Lookup needed here)
        sector = get_sector(symbol)
        
        # Fetch News and Sentiment (Real API + NLP needed here)
        stock_news = fetch_news_and_sentiment(symbol, name)
        
        # Append detailed news
        for news_item in stock_news:
            news_item['Sector'] = sector
            news_item['Exchange'] = exchange
            all_news_data.append(news_item)
            
            # Update Sector Summary
            sentiment_map = {"Positive": 1, "Negative": -1, "Neutral": 0}
            score = sentiment_map.get(news_item['Sentiment'], 0)
            
            if sector not in sector_summary:
                sector_summary[sector] = {"Total Score": 0, "News Count": 0}
            
            sector_summary[sector]["Total Score"] += score
            sector_summary[sector]["News Count"] += 1

    # 4. FINALIZE SECTOR ANALYSIS
    
    final_sector_df = pd.DataFrame.from_dict(sector_summary, orient='index').reset_index().rename(columns={'index': 'Sector'})
    
    # Calculate Average Sentiment Score and Overall Sentiment Classification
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
    
    # Clean up columns for output
    final_sector_df = final_sector_df.loc[:, ['Sector', 'News Count', 'Average Sentiment Score', 'Overall Sector Sentiment']]
    final_sector_df = final_sector_df.sort_values(by='Average Sentiment Score', ascending=False)


    # 5. SAVE TO EXCEL (.xlsx)
    
    print(f"\n--- Saving results to {OUTPUT_FILE} ---")
    
    # Create DataFrames for the two sheets
    df_detailed_news = pd.DataFrame(all_news_data)
    
    # Write to a single Excel file with multiple sheets
    try:
        with pd.ExcelWriter(OUTPUT_FILE, engine='xlsxwriter') as writer:
            # Sheet 1: Detailed News and Sentiment
            df_detailed_news.to_excel(writer, sheet_name='Detailed News & Sentiment', index=False)
            
            # Sheet 2: Sector-wise Analysis
            final_sector_df.to_excel(writer, sheet_name='Sector Analysis', index=False)
            
        print(f"Successfully saved detailed report and sector analysis to {OUTPUT_FILE}.")
        print("\n--- Process Complete ---")

    except Exception as e:
        print(f"An error occurred while saving the Excel file: {e}")

if __name__ == "__main__":
    run_analysis()