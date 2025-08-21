import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from wordcloud import WordCloud
from collections import Counter
import re
from datetime import datetime

# Set up the page
st.set_page_config(
    page_title="Job Market Analytics Dashboard",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load custom CSS
def load_css():
    st.markdown("""
    <style>
    .main-header {
        font-size: 3rem;
        color: #4361ee;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f8f9fc;
        padding: 1.5rem;
        border-radius: 12px;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
        text-align: center;
        height: 100%;
        border-top: 5px solid #4361ee;
    }
    .metric-card-1 {
        border-top: 5px solid #4361ee;
    }
    .metric-card-2 {
        border-top: 5px solid #3a0ca3;
    }
    .metric-card-3 {
        border-top: 5px solid #7209b7;
    }
    .metric-card-4 {
        border-top: 5px solid #f72585;
    }
    .metric-title {
        font-size: 1rem;
        color: #6c757d;
        margin-bottom: 0.5rem;
    }
    .metric-value {
        font-size: 2rem;
        font-weight: 700;
        color: #4361ee;
    }
    .metric-value-1 {
        color: #4361ee;
    }
    .metric-value-2 {
        color: #3a0ca3;
    }
    .metric-value-3 {
        color: #7209b7;
    }
    .metric-value-4 {
        color: #f72585;
    }
    
    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 24px;
        margin-top: 2rem;
    }
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        white-space: pre-wrap;
        background-color: #f0f2f6;
        border-radius: 8px 8px 0 0;
        gap: 1px;
        padding: 15px 25px;
        font-weight: 600;
        font-size: 16px;
        border: 1px solid #e0e0e0;
        transition: all 0.3s ease;
    }
    .stTabs [data-baseweb="tab"]:hover {
        background-color: #e6e9f0;
    }
    .stTabs [aria-selected="true"] {
        background-color: #4361ee;
        color: white;
        border-bottom: 3px solid #4361ee;
        box-shadow: 0 4px 8px rgba(67, 97, 238, 0.2);
    }
    
    /* Add spacing between columns and tabs */
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }
    .stTabs {
        margin-top: 2rem;
    }
    
    /* Column spacing */
    .css-1v0mbdj {
        margin-bottom: 2rem;
    }
    
    /* Custom spacing for metrics section */
    .metrics-section {
        margin-bottom: 3rem;
    }
    </style>
    """, unsafe_allow_html=True)

load_css()

# App title
st.markdown('<h1 class="main-header">💼 Job Market Analytics Dashboard</h1>', unsafe_allow_html=True)

# Load data function with caching
@st.cache_data
def load_data():
    try:
        # Try to load the actual dataset
        df = pd.read_csv("job_descriptions.csv") # download the csv file from https://www.kaggle.com/datasets/ravindrasinghrana/job-description-dataset?resource=download
        st.success("Successfully loaded job_descriptions.csv")
        
        # Map the actual column names to expected column names
        column_mapping = {
            'Job Title': 'job_title',
            'Company': 'company',
            'location': 'location',
            'Job Description': 'description',
            'skills': 'skills',
            'Job Posting Date': 'posted_date',
            'Experience': 'experience_level',
            'Work Type': 'employment_type'
        }
        
        # Rename columns that exist in the dataset
        for old_name, new_name in column_mapping.items():
            if old_name in df.columns:
                df.rename(columns={old_name: new_name}, inplace=True)
        
        return df
    except FileNotFoundError:
        st.warning("job_descriptions.csv not found. Using sample data for demonstration.")
        
        # Create synthetic data for demonstration
        job_titles = [
            "Data Scientist", "Software Engineer", "Product Manager", "UX Designer",
            "DevOps Engineer", "Data Analyst", "Frontend Developer", "Backend Developer",
            "ML Engineer", "Cloud Architect", "Cybersecurity Specialist", "QA Engineer"
        ]
        
        companies = [
            "Google", "Microsoft", "Amazon", "Apple", "Meta", "Netflix", "Twitter",
            "Uber", "Airbnb", "Tesla", "IBM", "Oracle", "Salesforce", "Adobe"
        ]
        
        locations = [
            "San Francisco, CA", "New York, NY", "Seattle, WA", "Austin, TX",
            "Boston, MA", "Chicago, IL", "Los Angeles, CA", "Remote"
        ]
        
        skills = [
            "Python SQL Machine Learning TensorFlow PyTorch",
            "Java JavaScript React Node.js Spring",
            "Product Management Agile Scrum JIRA",
            "Figma UI/UX Design Sketch Prototyping",
            "AWS Docker Kubernetes CI/CD",
            "Excel Tableau SQL Data Visualization",
            "HTML CSS JavaScript React Angular",
            "Java Python SQL APIs Microservices",
            "Python Machine Learning Deep Learning NLP",
            "AWS Azure GCP Cloud Infrastructure",
            "Cybersecurity Network Security Encryption",
            "Testing Automation Selenium JUnit"
        ]
        
        # Create a sample dataset
        data = {
            'job_title': [job_titles[i % len(job_titles)] for i in range(1000)],
            'company': [companies[i % len(companies)] for i in range(1000)],
            'location': [locations[i % len(locations)] for i in range(1000)],
            'description': [f"Description for {job_titles[i % len(job_titles)]} position at {companies[i % len(companies)]}" for i in range(1000)],
            'skills': [skills[i % len(skills)] for i in range(1000)],
            'posted_date': [pd.Timestamp(datetime(2023, (i % 12) + 1, (i % 28) + 1)) for i in range(1000)],
            'experience_level': [["Entry", "Mid", "Senior"][i % 3] for i in range(1000)],
            'employment_type': [["Full-time", "Part-time", "Contract"][i % 3] for i in range(1000)]
        }
        
        df = pd.DataFrame(data)
        return df

# Load the data
df = load_data()

# Check if the dataframe has the expected columns and create them if missing
if 'posted_date' not in df.columns:
    # Create a dummy date column if it doesn't exist
    df['posted_date'] = pd.date_range(start='2023-01-01', periods=len(df), freq='D')
    st.info("Added a 'posted_date' column for demonstration purposes.")

# Convert date column to datetime if it exists
if 'posted_date' in df.columns:
    if not pd.api.types.is_datetime64_any_dtype(df['posted_date']):
        df['posted_date'] = pd.to_datetime(df['posted_date'], errors='coerce')

# Sidebar filters
st.sidebar.header("Filters")

# Create filters only for columns that exist
if 'company' in df.columns:
    selected_companies = st.sidebar.multiselect(
        "Select Companies",
        options=df['company'].unique(),
        default=df['company'].unique()[:3]
    )
else:
    selected_companies = []

if 'location' in df.columns:
    selected_locations = st.sidebar.multiselect(
        "Select Locations",
        options=df['location'].unique(),
        default=df['location'].unique()[:3]
    )
else:
    selected_locations = []

if 'job_title' in df.columns:
    selected_job_titles = st.sidebar.multiselect(
        "Select Job Titles",
        options=df['job_title'].unique(),
        default=df['job_title'].unique()[:3]
    )
else:
    selected_job_titles = []

# Add experience level filter if the column exists
if 'experience_level' in df.columns:
    experience_levels = st.sidebar.multiselect(
        "Experience Level",
        options=df['experience_level'].unique(),
        default=df['experience_level'].unique()
    )
else:
    experience_levels = []

# Filter data based on selections
filter_conditions = pd.Series([True] * len(df))

if 'company' in df.columns and selected_companies:
    filter_conditions &= df['company'].isin(selected_companies)
if 'location' in df.columns and selected_locations:
    filter_conditions &= df['location'].isin(selected_locations)
if 'job_title' in df.columns and selected_job_titles:
    filter_conditions &= df['job_title'].isin(selected_job_titles)
if 'experience_level' in df.columns and experience_levels:
    filter_conditions &= df['experience_level'].isin(experience_levels)

filtered_df = df[filter_conditions]

# Key metrics with spacing
st.markdown('<div class="metrics-section">', unsafe_allow_html=True)
st.subheader("Key Metrics")
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown(f"""
    <div class="metric-card metric-card-1">
        <div class="metric-title">Total Jobs</div>
        <div class="metric-value metric-value-1">{len(filtered_df)}</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    company_count = filtered_df['company'].nunique() if 'company' in filtered_df.columns else 0
    st.markdown(f"""
    <div class="metric-card metric-card-2">
        <div class="metric-title">Companies</div>
        <div class="metric-value metric-value-2">{company_count}</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    job_title_count = filtered_df['job_title'].nunique() if 'job_title' in filtered_df.columns else 0
    st.markdown(f"""
    <div class="metric-card metric-card-3">
        <div class="metric-title">Job Titles</div>
        <div class="metric-value metric-value-3">{job_title_count}</div>
    </div>
    """, unsafe_allow_html=True)

with col4:
    location_count = filtered_df['location'].nunique() if 'location' in filtered_df.columns else 0
    st.markdown(f"""
    <div class="metric-card metric-card-4">
        <div class="metric-title">Locations</div>
        <div class="metric-value metric-value-4">{location_count}</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown('</div>', unsafe_allow_html=True)

# Tabs for different visualizations with spacing
tab1, tab2, tab3, tab4 = st.tabs(["📈 Job Trends", "🔧 Skills Analysis", "🏢 Company Insights", "🔍 Data Explorer"])

with tab1:
    st.subheader("Job Trends Over Time")
    
    if 'posted_date' in filtered_df.columns:
        # Time series of job postings
        jobs_over_time = filtered_df.groupby(filtered_df['posted_date'].dt.to_period('M')).size()
        jobs_over_time.index = jobs_over_time.index.astype(str)
        
        fig = px.line(
            x=jobs_over_time.index,
            y=jobs_over_time.values,
            title="Job Postings Over Time",
            labels={'x': 'Month', 'y': 'Number of Jobs'}
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.warning("No date information available for trend analysis.")
    
    # Job distribution by title
    col1, col2 = st.columns(2)
    
    with col1:
        if 'job_title' in filtered_df.columns:
            job_title_counts = filtered_df['job_title'].value_counts().head(10)
            fig = px.pie(
                values=job_title_counts.values,
                names=job_title_counts.index,
                title="Top 10 Job Titles"
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.warning("No job title data available.")
    
    with col2:
        if 'location' in filtered_df.columns:
            location_counts = filtered_df['location'].value_counts().head(10)
            fig = px.bar(
                x=location_counts.values,
                y=location_counts.index,
                orientation='h',
                title="Top 10 Locations",
                labels={'x': 'Number of Jobs', 'y': 'Location'}
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.warning("No location data available.")

with tab2:
    st.subheader("Skills Analysis")
    
    if 'skills' in filtered_df.columns:
        # Extract skills from the skills column
        all_skills = ' '.join(filtered_df['skills'].dropna().astype(str)).split()
        skill_counts = Counter(all_skills)
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Top skills chart
            top_skills = skill_counts.most_common(15)
            fig = px.bar(
                x=[count for skill, count in top_skills],
                y=[skill for skill, count in top_skills],
                orientation='h',
                title="Top 15 Skills in Demand",
                labels={'x': 'Frequency', 'y': 'Skill'}
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            if 'job_title' in filtered_df.columns:
                # Skills by job title
                job_skills = {}
                for title in filtered_df['job_title'].unique():
                    skills_text = ' '.join(filtered_df[filtered_df['job_title'] == title]['skills'].dropna().astype(str))
                    skills_list = skills_text.split()
                    job_skills[title] = Counter(skills_list)
                
                # Select a job title to view skills
                selected_title = st.selectbox("Select Job Title", options=filtered_df['job_title'].unique())
                
                if selected_title in job_skills:
                    top_skills = job_skills[selected_title].most_common(10)
                    fig = px.bar(
                        x=[count for skill, count in top_skills],
                        y=[skill for skill, count in top_skills],
                        orientation='h',
                        title=f"Top Skills for {selected_title}",
                        labels={'x': 'Frequency', 'y': 'Skill'}
                    )
                    st.plotly_chart(fig, use_container_width=True)
    else:
        st.warning("No skills data available for analysis.")

with tab3:
    st.subheader("Company Insights")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if 'company' in filtered_df.columns:
            # Jobs by company
            company_counts = filtered_df['company'].value_counts().head(10)
            fig = px.bar(
                x=company_counts.values,
                y=company_counts.index,
                orientation='h',
                title="Top 10 Companies",
                labels={'x': 'Number of Jobs', 'y': 'Company'}
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.warning("No company data available.")
    
    with col2:
        if 'company' in filtered_df.columns and 'experience_level' in filtered_df.columns:
            # Company vs Experience Level
            exp_by_company = pd.crosstab(filtered_df['company'], filtered_df['experience_level'])
            # Limit to top 10 companies for better visualization
            top_companies = filtered_df['company'].value_counts().head(10).index
            exp_by_company = exp_by_company.loc[top_companies]
            
            fig = px.bar(
                exp_by_company,
                title="Experience Level Distribution by Top 10 Companies",
                labels={'value': 'Number of Jobs', 'experience_level': 'Experience Level'}
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.warning("No company or experience level data available.")
    
    # Company hiring trends
    if 'company' in filtered_df.columns and 'posted_date' in filtered_df.columns:
        st.subheader("Company Hiring Trends")
        selected_company = st.selectbox("Select Company", options=filtered_df['company'].unique())
        
        company_data = filtered_df[filtered_df['company'] == selected_company]
        company_trend = company_data.groupby(company_data['posted_date'].dt.to_period('M')).size()
        company_trend.index = company_trend.index.astype(str)
        
        fig = px.line(
            x=company_trend.index,
            y=company_trend.values,
            title=f"Hiring Trend for {selected_company}",
            labels={'x': 'Month', 'y': 'Number of Jobs'}
        )
        st.plotly_chart(fig, use_container_width=True)

with tab4:
    st.subheader("Data Explorer")
    
    # Show raw data
    st.dataframe(filtered_df, use_container_width=True)
    
    # Download button
    csv = filtered_df.to_csv(index=False)
    st.download_button(
        label="Download Filtered Data as CSV",
        data=csv,
        file_name="filtered_job_data.csv",
        mime="text/csv"
    )
    
    # Data statistics
    st.subheader("Data Statistics")
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Column Information:**")
        column_info = {}
        for col in filtered_df.columns:
            if col == 'job_title':
                column_info[col] = "Title of the job position"
            elif col == 'company':
                column_info[col] = "Company offering the job"
            elif col == 'location':
                column_info[col] = "Job location"
            elif col == 'description':
                column_info[col] = "Job description"
            elif col == 'skills':
                column_info[col] = "Required skills"
            elif col == 'posted_date':
                column_info[col] = "Date when job was posted"
            elif col == 'experience_level':
                column_info[col] = "Entry, Mid, or Senior level"
            elif col == 'employment_type':
                column_info[col] = "Full-time, Part-time, or Contract"
            else:
                column_info[col] = "Additional data column"
        st.json(column_info)
    
    with col2:
        st.write("**Dataset Summary:**")
        st.text(f"Total records: {len(filtered_df)}")
        if 'posted_date' in filtered_df.columns:
            st.text(f"Date range: {filtered_df['posted_date'].min().date()} to {filtered_df['posted_date'].max().date()}")
        if 'company' in filtered_df.columns:
            st.text(f"Companies: {filtered_df['company'].nunique()}")
        if 'job_title' in filtered_df.columns:
            st.text(f"Job titles: {filtered_df['job_title'].nunique()}")

# Footer
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center'>
        <p>Job Market Analytics Dashboard | Created with Streamlit</p>
    </div>
    """,
    unsafe_allow_html=True

)
