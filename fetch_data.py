import requests
import urllib.request
import json
import pandas as pd

# API authentication with 2025 premier league season filter
API_TOKEN = 'API_TOKEN_HERE'
BASE_URL = 'https://api.football-data.org/v4/competitions/PL/standings?season=2025'

headers = {
    'X-Auth-Token': API_TOKEN
}

def fetch_leauge_standings():
    """Extract: Fetches league standings data from the API"""
    print("Connecting to the API...")
    
    # Make the API request
    if requests is not None:
        response = requests.get(BASE_URL, headers=headers)
        status = response.status_code
        text = response.text
        try:
            data = response.json()
        except Exception:
            data = json.loads(text)
    else:
        req = urllib.request.Request(BASE_URL, headers=headers)
        try:
            with urllib.request.urlopen(req) as resp:
                text = resp.read().decode('utf-8')
                status = resp.getcode()
                data = json.loads(text)
        except Exception as e:
            print(f"Error fetching data: {e}")
            return None

    if status != 200:
        print(f"Error fetching data: Status Code {status}")
        print(text)
        return None
    
    # Parse the deeply nested JSON to extract the standings
    standings_table = data["standings"][0]["table"]  # Corrected key
    
    parsed_teams = []
    
    for row in standings_table:
        team_metrics = {
            'Position': row['position'],
            'Team': row['team']['name'],
            'Played': row['playedGames'],
            'Won': row['won'],
            'Drawn': row['draw'],
            'Lost': row['lost'],
            'Points': row['points'],
            'GoalsFor': row['goalsFor'],
            'GoalsAgainst': row['goalsAgainst'],
            'GoalDifference': row['goalDifference']
        }
        parsed_teams.append(team_metrics)
    
    # Convert to a Pandas DataFrame
    df = pd.DataFrame(parsed_teams)
    return df

def clean_and_transform(df):
    """Transform: Cleans and transforms the raw data"""
    print("Transforming and adding custom data metrics...")
    
    # 1. Force columns to be numeric types (ignoring errors just in case)
    df['GoalsFor'] = pd.to_numeric(df['GoalsFor'], errors='coerce')
    df['Played'] = pd.to_numeric(df['Played'], errors='coerce')
    df['GoalsAgainst'] = pd.to_numeric(df['GoalsAgainst'], errors='coerce')
    df['Position'] = pd.to_numeric(df['Position'], errors='coerce')
    
    # 2. Fill any missing data with 0 just to prevent NaN calculations
    df = df.fillna(0)
    
    # 3. Calculate your custom metrics safely
    # We use a lambda function to handle cases where 'Played' might be 0 (like pre-season)
    df['GoalsPerMatch'] = df.apply(
        lambda row: round(row['GoalsFor'] / row['Played'], 2) if row['Played'] > 0 else 0, 
        axis=1
    )
    
    df['ConcededPerMatch'] = df.apply(
        lambda row: round(row['GoalsAgainst'] / row['Played'], 2) if row['Played'] > 0 else 0, 
        axis=1
    )
    
    return df

if __name__ == "__main__":
    # Run the extraction pipeline
    raw_df = fetch_leauge_standings()
    
    if raw_df is not None:
        # Run the transformation pipeline
        final_df = clean_and_transform(raw_df)
        
        """Load: Save data to a local CSV file"""
        output_file = "premier_league_standings.csv"
        final_df.to_csv(output_file, index=False)  # Corrected method name
        
        print(f"Cleaned dataset saved to {output_file}")
        print("\nPreview of your dataset:")
        print(final_df[['Position', 'Team', 'Points', 'GoalsPerMatch']].head())  # Corrected column names