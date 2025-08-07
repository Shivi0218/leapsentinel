import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
from datetime import datetime, timedelta
from streamlit_option_menu import option_menu

# ------------------------------------------
# Page Configuration & Styling
# ------------------------------------------
st.set_page_config(
    page_title="LeapSentinel | Brand Perception Monitor",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CHANGE: Updated CSS to use Streamlit's theme variables for dark/light mode compatibility.
st.markdown("""
<style>
    /* General App Styling using Streamlit's theme variables */
    .main {
        background-color: var(--background-color);
    }
    h1, h2, h3, h4, h5, h6 {
        color: var(--text-color);
    }

    /* Card-style container */
    .stContainer {
        border: 1px solid var(--gray-200);
        background: var(--secondary-background-color);
        border-radius: 12px;
        padding: 25px 30px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.05);
        margin-bottom: 25px;
        border-left: 6px solid var(--primary-color);
        transition: all 0.2s ease-in-out;
    }
    .stContainer:hover {
        box-shadow: 0 8px 16px rgba(0,0,0,0.1);
        transform: translateY(-3px);
    }
    
    /* Expander and Dropdown Styling */
    .streamlit-expanderHeader {
        font-weight: 600 !important;
        font-size: 18px !important;
        color: var(--text-color);
    }
    div[role="listbox"]{
        max-height: 200px !important;
    }

    /* Specific styles for mentions in Data Explorer */
    .mention-card {
        padding: 12px;
        border-radius: 8px;
        margin-bottom: 12px;
        border: 1px solid;
        font-size: 15px;
    }
    .mention-card-pos {
        background-color: #e9f5ec;
        border-color: #c3e6cb;
        color: #155724;
    }
    .mention-card-neg {
        background-color: #f8d7da;
        border-color: #f5c6cb;
        color: #721c24;
    }
</style>
""", unsafe_allow_html=True)

# ------------------------------------------
# Color Palette
# ------------------------------------------
# Note: These sentiment colors work well in both light and dark themes.
COLORS = {
    "Positive": "#28a745", # Green
    "Negative": "#dc3545", # Red
    "Neutral": "#6c757d",  # Gray
    "Primary": "#007bff"   # Blue (Streamlit's default primary color)
}

# ------------------------------------------
# Data Functions (No changes needed here)
# ------------------------------------------
@st.cache_data(show_spinner=False)
def get_mock_data():
    base_date = datetime.now()
    data = [
        ("LeapScholar is a great platform for study abroad advice.", "Twitter", base_date - timedelta(days=1)),
        ("I'm not satisfied with LeapScholar's counseling services.", "Reddit", base_date - timedelta(days=1)),
        ("LeapScholar helped me get into my dream university. The loan process was smooth too!", "Quora", base_date - timedelta(days=2)),
        ("Is LeapScholar really worth the cost? Seems expensive.", "Twitter", base_date - timedelta(days=2)),
        ("I had a mixed experience with the LeapScholar IELTS prep.", "Reddit", base_date - timedelta(days=3)),
        ("LeapScholar is an amazing place for overseas education help.", "Google Reviews", base_date - timedelta(days=3)),
        ("Worst experience with LeapScholar, wouldn't recommend it. The agent was rude.", "Twitter", base_date - timedelta(days=4)),
        ("I got a scholarship thanks to LeapScholar!", "Facebook", base_date - timedelta(days=4)),
        ("Too many follow-up calls from LeapScholar agents. Feels like spam.", "Reddit", base_date - timedelta(days=5)),
        ("Great customer support from LeapScholar's team.", "Google Reviews", base_date - timedelta(days=5)),
        ("LeapScholar's visa guidance was spot on!", "Quora", base_date - timedelta(days=6)),
        ("LeapScholar counselors lacked clarity. Very confusing advice.", "Twitter", base_date - timedelta(days=6)),
        ("Thanks to LeapScholar, I got admitted to my dream college.", "Facebook", base_date - timedelta(days=7)),
        ("LeapScholar feels very sales-driven sometimes.", "Reddit", base_date - timedelta(days=7)),
        ("The financial guidance and loan assistance from LeapScholar was a lifesaver.", "Quora", base_date - timedelta(days=8)),
        ("Their IELTS material needs a serious update.", "Twitter", base_date - timedelta(days=8)),
        ("The platform is user-friendly, but the counseling cost is high.", "Google Reviews", base_date - timedelta(days=9)),
        ("My LeapScholar mentor was fantastic! So knowledgeable about UK universities.", "Facebook", base_date - timedelta(days=9)),
        ("Prompt support and detailed answers. Highly satisfied!", "Twitter", base_date - timedelta(days=5)),
        ("Application process is complex, but LeapScholar made it easy.", "Reddit", base_date - timedelta(days=4)),
        ("Found better IELTS materials elsewhere.", "Quora", base_date - timedelta(days=3)),
        ("The team is proactive and follows up regularly. Feels personalized.", "Facebook", base_date - timedelta(days=2)),
        ("Not happy with the loan partners suggested.", "Google Reviews", base_date - timedelta(days=7)),
        ("LeapScholar handled my journey, from counseling to scholarships. Thankful!", "Twitter", base_date - timedelta(days=3)),
        ("Visa approval after LeapScholar’s mock interview! Great trainers.", "Reddit", base_date - timedelta(days=2)),
        ("The counselors were polite but didn't understand my specific needs.", "Google Reviews", base_date - timedelta(days=8)),
        ("Amazing community on their forums; learned a lot.", "Quora", base_date - timedelta(days=10)),
        ("Pricey packages. Wish there were more budget options.", "Facebook", base_date - timedelta(days=6)),
        ("Their IELTS practice app is buggy. Needs improvement.", "Twitter", base_date - timedelta(days=6)),
        ("Despite a few hiccups, overall experience was good.", "Reddit", base_date - timedelta(days=5)),
        ("My friend referred me—got a discount. Nice referral program.", "Quora", base_date - timedelta(days=7)),
        ("LeapScholar spammed my inbox. Please respect my privacy.", "Google Reviews", base_date - timedelta(days=5)),
        ("Late response to queries. Had to wait days.", "Facebook", base_date - timedelta(days=8)),
        ("Top-notch webinar sessions on visa process.", "Twitter", base_date - timedelta(days=4)),
        ("Still waiting on my application feedback.", "Reddit", base_date - timedelta(days=2)),
        ("The payment gateway failed during enrollment.", "Google Reviews", base_date - timedelta(days=3)),
        ("Their alumni network helped me a lot while settling in UK.", "Quora", base_date - timedelta(days=2)),
        ("LeapScholar’s blog is a goldmine for info.", "Facebook", base_date - timedelta(days=1)),
        ("Pushy sales tactics from some agents.", "Twitter", base_date - timedelta(days=6)),
        ("Counselor was attentive and explained the process step by step.", "Google Reviews", base_date - timedelta(days=2)),
        ("Very smooth documentation support for my visa.", "Reddit", base_date - timedelta(days=1)),
        ("Friendly staff. Replied instantly on WhatsApp.", "Facebook", base_date - timedelta(days=2)),
        ("Got offer letters from 3 universities! Thank you LeapScholar team.", "Twitter", base_date - timedelta(days=3)),
        ("Hard to get in touch over the phone sometimes.", "Google Reviews", base_date - timedelta(days=4)),
        ("Training sessions are practical but could be longer.", "Quora", base_date - timedelta(days=1)),
        ("Felt a bit lost in choosing the right country.", "Reddit", base_date - timedelta(days=3)),
        ("LeapScholar provided the SOP review I needed.", "Facebook", base_date - timedelta(days=8)),
        ("Loved their live sessions with university alumni.", "Twitter", base_date - timedelta(days=1)),
    ]
    df = pd.DataFrame(data, columns=["mention", "source", "timestamp"])
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    return df

@st.cache_data(show_spinner=False)
def analyze_data(df):
    analyzer = SentimentIntensityAnalyzer()
    df['sentiment_score'] = df['mention'].apply(lambda x: analyzer.polarity_scores(x)['compound'])
    def get_sentiment_label(score):
        if score >= 0.05: return 'Positive'
        if score <= -0.05: return 'Negative'
        return 'Neutral'
    df['sentiment_label'] = df['sentiment_score'].apply(get_sentiment_label)
    theme_keywords = {
        "Counseling": ["counseling", "counselor", "advice", "guidance", "mentor"],
        "Finance/Loan": ["loan", "financial", "scholarship", "cost", "expensive", "price"],
        "Test Prep (IELTS)": ["ielts", "test prep", "material"],
        "Visa": ["visa", "documentation"],
        "Customer Service": ["support", "agent", "calls", "spam", "rude", "customer", "queries"],
        "Admission Success": ["admitted", "admission", "dream university", "dream college", "offer letter"]
    }
    def get_theme(mention):
        mention_lower = mention.lower()
        for theme, keywords in theme_keywords.items():
            if any(keyword in mention_lower for keyword in keywords):
                return theme
        return "General Feedback"
    df['theme'] = df['mention'].apply(get_theme)
    return df

# ------------------------------------------
# Visual & UI Helper Functions
# ------------------------------------------
def create_sentiment_gauge(score):
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=score,
        domain={'x': [0, 1], 'y': [0, 1]},
        title={'text': "Overall Sentiment", 'font': {'size': 20}},
        number={'font': {'size': 48}, 'valueformat': '.2f'},
        gauge={
            'axis': {'range': [-1, 1], 'tickwidth': 1},
            'bar': {'color': COLORS['Primary'], 'thickness': 0.8},
            'steps': [
                {'range': [-1, -0.05], 'color': '#dc3545'},
                {'range': [-0.05, 0.05], 'color': '#6c757d'},
                {'range': [0.05, 1], 'color': '#28a745'}],
        }))
    # CHANGE: Added theme-aware template and transparent background
    fig.update_layout(
        template="streamlit",
        height=280,
        margin=dict(l=20, r=20, t=50, b=20),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)'
    )
    return fig

def generate_ai_summary(df):
    if df.empty:
        return "No data available for the selected filters."
    avg_score = df['sentiment_score'].mean()
    pos_perc = (df['sentiment_label'] == 'Positive').sum() / len(df) * 100
    neg_perc = (df['sentiment_label'] == 'Negative').sum() / len(df) * 100
    if avg_score > 0.2: sentiment_trend = f"overwhelmingly positive ({pos_perc:.0f}%)"
    elif avg_score > 0.05: sentiment_trend = f"largely positive ({pos_perc:.0f}%)"
    elif avg_score < -0.2: sentiment_trend = f"overwhelmingly negative ({neg_perc:.0f}%)"
    elif avg_score < -0.05: sentiment_trend = f"largely negative ({neg_perc:.0f}%)"
    else: sentiment_trend = "mixed or neutral"
    top_theme = df['theme'].mode()[0]
    top_source = df['source'].mode()[0]
    theme_sentiment = df.groupby('theme')['sentiment_score'].mean()
    best_theme = theme_sentiment.idxmax()
    worst_theme = theme_sentiment.idxmin()
    def color_sentiment_text(text, sentiment):
        color = COLORS['Positive'] if 'positive' in sentiment else COLORS['Negative'] if 'negative' in sentiment else COLORS['Neutral']
        return f'<span style="color:{color}; font-weight:700;">{text}</span>'
    summary = f"""
    <div style="font-size: 16px; line-height: 1.7;">
    For the selected period, brand perception is {color_sentiment_text(sentiment_trend, sentiment_trend)}. 
    The most discussed topic is <b>{top_theme}</b>, with most mentions originating from <b>{top_source}</b>.<br><br>
    <p><b>📈 Strengths:</b> The brand receives its most positive feedback in the area of <b>{best_theme}</b>.</p>
    <p><b>📉 Areas for Improvement:</b> The most critical feedback is centered around <b>{worst_theme}</b>.</p>
    <p><b>💡 Recommendations:</b></p>
    <ul>
        <li>Double down on improving <b>{worst_theme}</b> to enhance overall satisfaction.</li>
        <li>Leverage positive sentiment around <b>{best_theme}</b> in upcoming marketing campaigns.</li>
        <li>Engage with the community on <b>{top_source}</b> to address feedback proactively.</li>
    </ul>
    </div>
    """
    return summary

def style_dataframe(df):
    return df.style.background_gradient(
        cmap='RdYlGn', subset=['sentiment_score'], vmin=-1, vmax=1
    ).format({
        'sentiment_score': '{:.2f}',
        'timestamp': '{:%d-%b-%Y}'
    }).set_properties(**{'text-align': 'left'})

# ------------------------------------------
# Main App Structure
# ------------------------------------------
base_df = get_mock_data()
processed_df = analyze_data(base_df)

with st.sidebar:
    st.title(" LeapSentinel")
    st.markdown("---")
    st.markdown("#### ⚙️ Control Panel")
    st.markdown("Use these filters to refine the data.")

    min_date = processed_df['timestamp'].min().date()
    max_date = processed_df['timestamp'].max().date()

    start_date = st.date_input("Start Date", value=min_date, min_value=min_date, max_value=max_date)
    end_date = st.date_input("End Date", value=max_date, min_value=start_date, max_value=max_date)
    
    selected_sentiments = st.multiselect(
        "Sentiment Category",
        options=processed_df['sentiment_label'].unique(),
        default=list(processed_df['sentiment_label'].unique())
    )
    selected_sources = st.multiselect(
        "Mention Source",
        options=processed_df['source'].unique(),
        default=list(processed_df['source'].unique())
    )
    keyword_search = st.text_input("Search by Keyword", placeholder="e.g., visa, loan, agent")

    if st.button("🔄 Reset Filters"):
        st.experimental_rerun()

start_datetime = datetime.combine(start_date, datetime.min.time())
end_datetime = datetime.combine(end_date, datetime.max.time())

filtered_df = processed_df[
    (processed_df['timestamp'] >= start_datetime) &
    (processed_df['timestamp'] <= end_datetime) &
    (processed_df['sentiment_label'].isin(selected_sentiments)) &
    (processed_df['source'].isin(selected_sources))
]
if keyword_search:
    filtered_df = filtered_df[filtered_df['mention'].str.contains(keyword_search, case=False, na=False)]

st.title("LeapSentinel")
st.markdown("### A Brand Perception Monitoring Dashboard for LeapScholar")

# CHANGE: Updated option_menu styles for theme compatibility.
selected = option_menu(
    menu_title=None,
    options=["Executive Summary", "Thematic Analysis", "Data Explorer"],
    icons=["clipboard-data", "chat-square-text", "search"],
    menu_icon="cast",
    default_index=0,
    orientation="horizontal",
    styles={
        "container": {"padding": "0!important", "background-color": "transparent", "border-radius": "10px"},
        "icon": {"color": "var(--primary-color)", "font-size": "20px"},
        "nav-link": {
            "font-size": "16px",
            "font-weight": "500",
            "text-align": "center",
            "margin": "0px",
            "--hover-color": "var(--gray-700)",
            "background-color": "transparent", # Make non-selected tabs transparent
        },
        "nav-link-selected": {
            "background-color": "var(--primary-color)",
            "color": "white",
            "border-radius": "8px",
        },
    }
)

if filtered_df.empty:
    st.warning("No data matches the selected filters. Please broaden your criteria.")
else:
    if selected == "Executive Summary":
        col1, col2 = st.columns([2, 3])
        with col1:
             with st.container():
                st.markdown('<div class="stContainer">', unsafe_allow_html=True)
                st.plotly_chart(create_sentiment_gauge(filtered_df['sentiment_score'].mean()), use_container_width=True)
                st.markdown("<p style='text-align:center; color:var(--gray-600); font-size:14px; margin-top:-25px;'>Score Range: -1 (Negative) to 1 (Positive)</p>", unsafe_allow_html=True)
                st.markdown('</div>', unsafe_allow_html=True)
        with col2:
            with st.container():
                st.markdown('<div class="stContainer">', unsafe_allow_html=True)
                st.subheader("🤖 AI-Generated Insights")
                st.markdown(generate_ai_summary(filtered_df), unsafe_allow_html=True)
                st.markdown('</div>', unsafe_allow_html=True)

        st.markdown("---")
        
        c1, c2 = st.columns(2)
        with c1:
            st.markdown('<div class="stContainer">', unsafe_allow_html=True)
            st.subheader("📊 Sentiment Distribution")
            sentiment_counts = filtered_df['sentiment_label'].value_counts()
            fig_pie = px.pie(
                values=sentiment_counts.values,
                names=sentiment_counts.index,
                color=sentiment_counts.index,
                color_discrete_map=COLORS,
                hole=0.4,
                template="streamlit" # CHANGE: Added template
            )
            fig_pie.update_traces(textposition='inside', textinfo='percent+label', marker=dict(line=dict(color='var(--background-color)', width=4)))
            fig_pie.update_layout(showlegend=False, margin=dict(t=20, b=20, l=20, r=20), height=350, paper_bgcolor='rgba(0,0,0,0)')
            st.plotly_chart(fig_pie, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)
        
        with c2:
            st.markdown('<div class="stContainer">', unsafe_allow_html=True)
            st.subheader("📈 Sentiment Trend Over Time")
            time_series_df = filtered_df.set_index('timestamp').resample('D')['sentiment_score'].mean().fillna(0)
            fig_time = px.area(
                time_series_df,
                y='sentiment_score',
                labels={"sentiment_score": "Average Sentiment Score", "timestamp": "Date"},
                template="streamlit" # CHANGE: Added template
            )
            fig_time.update_layout(height=350, margin=dict(t=20, b=20, l=20, r=20), paper_bgcolor='rgba(0,0,0,0)')
            st.plotly_chart(fig_time, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)

    elif selected == "Thematic Analysis":
        st.markdown('<div class="stContainer">', unsafe_allow_html=True)
        st.subheader("💬 Deep Dive into Conversation Topics")
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("<h5>Volume of Conversation by Theme</h5>", unsafe_allow_html=True)
            theme_counts = filtered_df['theme'].value_counts()
            fig_theme = px.bar(
                theme_counts,
                x=theme_counts.values,
                y=theme_counts.index,
                orientation='h',
                labels={"x": "Number of Mentions", "y": "Theme"},
                text_auto=True,
                template="streamlit" # CHANGE: Added template
            )
            fig_theme.update_traces(marker_color='var(--primary-color)')
            fig_theme.update_layout(showlegend=False, yaxis={'categoryorder': 'total ascending'}, height=400, paper_bgcolor='rgba(0,0,0,0)')
            st.plotly_chart(fig_theme, use_container_width=True)
        with c2:
            st.markdown("<h5>Average Sentiment by Theme</h5>", unsafe_allow_html=True)
            theme_sentiment = filtered_df.groupby('theme')['sentiment_score'].mean().sort_values()
            fig_theme_sent = px.bar(
                theme_sentiment,
                orientation='h',
                labels={"value": "Avg. Sentiment Score", "index": "Theme"},
                color=theme_sentiment.values,
                color_continuous_scale='RdYlGn',
                range_color=[-1,1],
                template="streamlit" # CHANGE: Added template
            )
            fig_theme_sent.update_layout(height=400, paper_bgcolor='rgba(0,0,0,0)')
            fig_theme_sent.update_coloraxes(colorbar_title="Sentiment")
            st.plotly_chart(fig_theme_sent, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    elif selected == "Data Explorer":
        st.markdown('<div class="stContainer">', unsafe_allow_html=True)
        st.subheader("🔎 Browse Individual Mentions")
        
        data_view = filtered_df.copy()
        # Note: The styled dataframe does not support theme variables yet. It will look best in light mode.
        st.dataframe(
            style_dataframe(data_view[['timestamp', 'mention', 'source', 'theme', 'sentiment_label', 'sentiment_score']]),
            use_container_width=True,
            height=400
        )
        csv = data_view.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Download Filtered Data as CSV",
            data=csv,
            file_name='leapsentinel_filtered_data.csv',
            mime='text/csv'
        )
        st.markdown("---")
        with st.expander("🚨 View Top Positive & Negative Mentions"):
            c1, c2 = st.columns(2)
            with c1:
                st.markdown("<h5>Top 5 Negative Mentions</h5>", unsafe_allow_html=True)
                negatives = data_view[data_view['sentiment_label'] == 'Negative'].nsmallest(5, 'sentiment_score')
                if negatives.empty:
                    st.info("No negative mentions in the filtered data.")
                for _, row in negatives.iterrows():
                    st.markdown(f"""
                    <div class="mention-card mention-card-neg">
                        <b>Score: {row['sentiment_score']:.2f}</b> | <i>{row['source']} on {row['timestamp']:%b %d}</i><br>
                        {row['mention']}
                    </div>
                    """, unsafe_allow_html=True)
            with c2:
                st.markdown("<h5>Top 5 Positive Mentions</h5>", unsafe_allow_html=True)
                positives = data_view[data_view['sentiment_label'] == 'Positive'].nlargest(5, 'sentiment_score')
                if positives.empty:
                    st.info("No positive mentions in the filtered data.")
                for _, row in positives.iterrows():
                    st.markdown(f"""
                    <div class="mention-card mention-card-pos">
                        <b>Score: {row['sentiment_score']:.2f}</b> | <i>{row['source']} on {row['timestamp']:%b %d}</i><br>
                        {row['mention']}
                    </div>
                    """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)