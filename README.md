# LFX Organization Explorer

A Streamlit web application for discovering and analyzing Linux Foundation projects to find the best opportunities for open source contributions.

## Features

### 🎯 Smart Discovery
- **Multi-tier organization filtering** by maturity level (incubating/sandboxing)
- **Project size categories** from emerging (0-99 stars) to established (1000+ stars)
- **Activity-based filtering** by recent commits and contributor engagement
- **Technology stack matching** by programming languages

### 📊 Comprehensive Analytics
- **Contribution scoring algorithm** weighing recent activity, community health, and project stability
- **Interactive visualizations** showing activity vs popularity relationships
- **Language and category trend analysis**
- **Project size distribution insights**

### 🏆 Smart Recommendations
- **Top-ranked organizations** based on contribution-friendly scores
- **Detailed project cards** with key metrics and direct links
- **Beginner-friendly identification** for new contributors
- **Growth potential analysis** for impactful contributions

## Quick Start

1. **Install dependencies:**
   ```bash
   uv sync
   ```

2. **Generate the data:**
   ```bash
   uv run main.py
   ```

3. **Run the app:**
   ```bash
   uv run streamlit run streamlit_app.py
   ```

4. **Open in browser:**
   Navigate to `http://localhost:8501`

## App Structure

### 📊 Overview Tab
- Key metrics dashboard
- Project size and maturity distributions
- Quick insights into the filtered dataset

### 🏆 Rankings Tab
- Top 20 recommended organizations
- Detailed project information cards
- Direct links to homepages and repositories
- Contribution-friendly scoring explanations

### 📈 Analytics Tab
- Activity vs Popularity scatter plot
- Programming language trends
- Category breakdown analysis
- Interactive visualizations for data exploration

### 🔍 Detailed View Tab
- Searchable organization table
- Sortable by multiple criteria
- Comprehensive project metrics
- Export-friendly data view

## Filtering Options

- **Maturity Level:** Focus on incubating or sandboxing projects
- **Project Size:** Filter by star count ranges and categories
- **Recent Activity:** Set maximum days since last commit
- **Categories:** Choose specific technology domains
- **Search:** Find projects by name or description

## Contribution Scoring Algorithm

The app uses a weighted scoring system to rank organizations by contribution-friendliness:

- **Recent Activity (40%):** Projects with recent commits score higher
- **Community Health (30%):** Based on contributor count and engagement
- **Project Maturity Balance (20%):** Sweet spot between too new and too established
- **Repository Diversity (10%):** Multi-repo projects often offer more opportunities

## Data Source

The app processes data from `ultimate.json`, which contains:
- 177 Linux Foundation organizations
- GitHub repository metrics (stars, commits, contributors)
- Project metadata (categories, maturity levels, descriptions)
- Technology stack information (languages, frameworks)

Perfect for finding your next open source contribution opportunity! 🚀
