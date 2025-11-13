import streamlit as st
import pandas as pd
import json
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
from typing import List, Dict, Any

@st.cache_data
def load_data() -> List[Dict[str, Any]]:
    """Load and cache the ultimate.json data"""
    with open('ultimate.json', 'r') as f:
        data = json.load(f)
    return data

@st.cache_data
def preprocess_data(data: List[Dict[str, Any]]) -> pd.DataFrame:
    """Convert JSON data to DataFrame with additional computed columns"""
    df = pd.DataFrame(data)
    
    # Extract latest commit timestamp
    def extract_commit_date(org):
        if org.get('primary_repository') and org['primary_repository'].get('latest_commit'):
            commit_info = org['primary_repository']['latest_commit']
            if isinstance(commit_info, dict) and commit_info.get('ts'):
                return pd.to_datetime(commit_info['ts'])
        return None
    
    df['latest_commit_date'] = df.apply(extract_commit_date, axis=1)
    # Handle timezone-aware datetime conversion
    now = pd.Timestamp.now(tz='UTC')
    # Convert latest_commit_date to UTC if it has timezone info, otherwise assume UTC
    df['latest_commit_date'] = pd.to_datetime(df['latest_commit_date'], utc=True)
    df['days_since_commit'] = (now - df['latest_commit_date']).dt.days
    
    # Extract contributor count
    def extract_contributors(org):
        if org.get('primary_repository') and org['primary_repository'].get('contributors'):
            contrib_info = org['primary_repository']['contributors']
            if isinstance(contrib_info, dict):
                return contrib_info.get('count', 0)
        return 0
    
    df['contributor_count'] = df.apply(extract_contributors, axis=1)
    
    # Create project size categories
    def categorize_project_size(stars):
        if stars == 0:
            return "New Project (0 stars)"
        elif stars < 100:
            return "Emerging (1-99 stars)"
        elif stars < 1000:
            return "Growing (100-999 stars)"
        else:
            return "Established (1000+ stars)"
    
    df['project_size_category'] = df['total_stars'].apply(categorize_project_size)
    
    # Extract primary language
    def extract_primary_language(org):
        if org.get('primary_repository') and org['primary_repository'].get('languages'):
            languages = org['primary_repository']['languages']
            if languages:
                return max(languages.keys(), key=lambda k: languages[k])
        return "Unknown"
    
    df['primary_language'] = df.apply(extract_primary_language, axis=1)
    
    return df

def calculate_contribution_score(row):
    """Calculate a contribution-friendly score based on multiple factors"""
    score = 0
    
    # Recent activity (40% weight)
    if pd.notna(row['days_since_commit']):
        if row['days_since_commit'] <= 7:
            score += 40
        elif row['days_since_commit'] <= 30:
            score += 30
        elif row['days_since_commit'] <= 90:
            score += 20
        else:
            score += 5
    
    # Community size (30% weight)
    if row['contributor_count'] > 100:
        score += 30
    elif row['contributor_count'] > 50:
        score += 25
    elif row['contributor_count'] > 10:
        score += 20
    elif row['contributor_count'] > 0:
        score += 15
    
    # Project maturity balance (20% weight)
    stars = row['total_stars']
    if 100 <= stars <= 5000:  # Sweet spot for contributions
        score += 20
    elif stars > 5000:
        score += 15
    elif stars > 10:
        score += 10
    elif stars > 0:
        score += 5
    
    # Repository count (10% weight)
    if row['repository_count'] > 1:
        score += 10
    else:
        score += 5
    
    return score

def main():
    st.set_page_config(
        page_title="LFX Organization Explorer",
        page_icon="🚀",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    st.title("🚀 LFX Organization Explorer")
    st.markdown("**Discover the best Linux Foundation projects for your next contribution**")
    
    # Load and preprocess data
    data = load_data()
    df = preprocess_data(data)
    df['contribution_score'] = df.apply(calculate_contribution_score, axis=1)
    
    # Sidebar filters
    st.sidebar.header("🔍 Filters")
    
    # Maturity filter
    maturity_options = list(df['maturity'].unique())
    selected_maturity = st.sidebar.multiselect(
        "Maturity Level",
        maturity_options,
        default=maturity_options
    )
    
    # Project size filter
    size_options = list(df['project_size_category'].unique())
    selected_sizes = st.sidebar.multiselect(
        "Project Size",
        size_options,
        default=size_options
    )
    
    # Star range filter
    min_stars, max_stars = st.sidebar.slider(
        "Star Count Range",
        min_value=int(df['total_stars'].min()),
        max_value=int(df['total_stars'].max()),
        value=(int(df['total_stars'].min()), int(df['total_stars'].max())),
        step=10
    )
    
    # Days since last commit filter
    max_days = st.sidebar.slider(
        "Max Days Since Last Commit",
        min_value=0,
        max_value=365,
        value=180,
        step=7
    )
    
    # Category filter
    categories = list(df['category'].unique())
    selected_categories = st.sidebar.multiselect(
        "Categories",
        categories,
        default=categories
    )
    
    # Apply filters
    filtered_df = df[
        (df['maturity'].isin(selected_maturity)) &
        (df['project_size_category'].isin(selected_sizes)) &
        (df['total_stars'] >= min_stars) &
        (df['total_stars'] <= max_stars) &
        (df['days_since_commit'] <= max_days) &
        (df['category'].isin(selected_categories))
    ].copy()
    
    if len(filtered_df) == 0:
        st.warning("No organizations match your filters. Try adjusting the criteria.")
        return
    
    # Main content tabs
    tab1, tab2, tab3, tab4 = st.tabs(["📊 Overview", "🏆 Rankings", "📈 Analytics", "🔍 Detailed View"])
    
    with tab1:
        st.header("Overview")
        
        # Key metrics
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Organizations", len(filtered_df))
        with col2:
            st.metric("Avg Stars", f"{filtered_df['total_stars'].mean():.0f}")
        with col3:
            avg_days = filtered_df['days_since_commit'].mean()
            st.metric("Avg Days Since Commit", f"{avg_days:.0f}" if pd.notna(avg_days) else "N/A")
        with col4:
            st.metric("Avg Contributors", f"{filtered_df['contributor_count'].mean():.0f}")
        
        # Charts
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Project Size Distribution")
            size_counts = filtered_df['project_size_category'].value_counts()
            fig = px.pie(values=size_counts.values, names=size_counts.index)
            st.plotly_chart(fig, width='stretch')
        
        with col2:
            st.subheader("Maturity Level Distribution")
            maturity_counts = filtered_df['maturity'].value_counts()
            fig = px.bar(x=maturity_counts.index, y=maturity_counts.values)
            fig.update_layout(xaxis_title="Maturity", yaxis_title="Count")
            st.plotly_chart(fig, width='stretch')
    
    with tab2:
        st.header("🏆 Top Recommendations")
        
        # Sort by contribution score
        top_orgs = filtered_df.nlargest(20, 'contribution_score')
        
        for i, (idx, org) in enumerate(top_orgs.iterrows()):
            with st.expander(f"#{i + 1} {org['name']} (Score: {org['contribution_score']:.0f})"):
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.write(f"**Maturity:** {org['maturity']}")
                    st.write(f"**Category:** {org['category']}")
                    st.write(f"**Stars:** {org['total_stars']:,}")
                
                with col2:
                    st.write(f"**Contributors:** {org['contributor_count']}")
                    if pd.notna(org['days_since_commit']):
                        st.write(f"**Days since commit:** {org['days_since_commit']:.0f}")
                    st.write(f"**Primary Language:** {org['primary_language']}")
                
                with col3:
                    if org['homepage_url']:
                        st.markdown(f"[🌐 Homepage]({org['homepage_url']})")
                    if org.get('primary_repository') and isinstance(org['primary_repository'], dict) and org['primary_repository'].get('url'):
                        st.markdown(f"[📁 Repository]({org['primary_repository']['url']})")
                
                if org['description']:
                    st.write(f"**Description:** {org['description']}")
    
    with tab3:
        st.header("📈 Analytics")
        
        # Activity vs Popularity scatter plot
        st.subheader("Activity vs Popularity")
        fig = px.scatter(
            filtered_df,
            x='total_stars',
            y='days_since_commit',
            color='maturity',
            size='contributor_count',
            hover_name='name',
            hover_data=['category', 'primary_language'],
            labels={
                'total_stars': 'Total Stars',
                'days_since_commit': 'Days Since Last Commit',
                'contributor_count': 'Contributors'
            }
        )
        fig.update_layout(height=500)
        st.plotly_chart(fig, use_container_width=True)
        
        # Language distribution
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Popular Languages")
            lang_counts = filtered_df['primary_language'].value_counts().head(10)
            fig = px.bar(
                x=lang_counts.values,
                y=lang_counts.index,
                orientation='h'
            )
            fig.update_layout(yaxis_title="Language", xaxis_title="Count")
            st.plotly_chart(fig, width='stretch')
        
        with col2:
            st.subheader("Category Breakdown")
            cat_counts = filtered_df['category'].value_counts().head(10)
            fig = px.bar(x=cat_counts.index, y=cat_counts.values)
            fig.update_layout(xaxis_title="Category", yaxis_title="Count")
            fig.update_xaxes(tickangle=45)
            st.plotly_chart(fig, width='stretch')
    
    with tab4:
        st.header("🔍 Detailed Organization List")
        
        # Search functionality
        search_term = st.text_input("Search organizations:", placeholder="Enter name or description...")
        
        display_df = filtered_df.copy()
        if search_term:
            name_mask = filtered_df['name'].str.contains(search_term, case=False, na=False)
            desc_mask = filtered_df['description'].str.contains(search_term, case=False, na=False)
            search_mask = name_mask | desc_mask
            display_df = filtered_df[search_mask].copy()
        
        # Sort options
        sort_by = st.selectbox(
            "Sort by:",
            ["contribution_score", "total_stars", "days_since_commit", "contributor_count", "name"]
        )
        sort_ascending = st.checkbox("Sort ascending", value=False)
        
        display_df = display_df.sort_values(sort_by, ascending=sort_ascending)
        
        # Display table
        columns_to_show = [
            'name', 'maturity', 'category', 'total_stars', 
            'contributor_count', 'days_since_commit', 'primary_language', 'contribution_score'
        ]
        
        st.dataframe(
            display_df[columns_to_show].reset_index(drop=True),
            width='stretch',
            height=400
        )
        
        st.write(f"Showing {len(display_df)} of {len(filtered_df)} organizations")

if __name__ == "__main__":
    main()