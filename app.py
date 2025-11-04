import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import warnings
warnings.filterwarnings('ignore')

# Import our custom modules
from data_generator import BlinkitDataGenerator
from blinkit_analysis import BlinkitAnalyzer

# Page configuration
st.set_page_config(
    page_title="Blinkit Analytics Dashboard",
    page_icon="🚚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #FF6B6B;
        text-align: center;
        margin-bottom: 2rem;
        font-weight: bold;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 15px;
        color: white;
        text-align: center;
    }
    .section-header {
        border-left: 5px solid #FF6B6B;
        padding-left: 1rem;
        margin: 2rem 0 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    """Load data with caching"""
    try:
        analyzer = BlinkitAnalyzer('blinkit_data.csv')
        return analyzer.df, analyzer
    except FileNotFoundError:
        st.warning("No data file found. Generating sample data...")
        generator = BlinkitDataGenerator()
        df = generator.generate_data(1000)
        generator.save_data(df)
        analyzer = BlinkitAnalyzer('blinkit_data.csv')
        return analyzer.df, analyzer

def generate_new_data():
    """Generate new dataset"""
    if st.sidebar.button("🔄 Generate New Data"):
        with st.spinner("Generating new data... This may take a moment."):
            generator = BlinkitDataGenerator()
            df = generator.generate_data(5000)
            generator.save_data(df)
            st.success("✅ New data generated successfully!")
            st.rerun()

def main():
    # Header
    st.markdown('<h1 class="main-header">🚚 Blinkit Delivery Analytics Dashboard</h1>', 
                unsafe_allow_html=True)
    
    # Load data
    df, analyzer = load_data()
    
    # Sidebar
    st.sidebar.title("🔧 Control Panel")
    
    # Data generation option
    generate_new_data()
    
    # Filters
    st.sidebar.header("📊 Filters")
    
    # Date range
    min_date = df['order_date'].min()
    max_date = df['order_date'].max()
    date_range = st.sidebar.date_input(
        "📅 Date Range",
        [min_date, max_date],
        min_value=min_date,
        max_value=max_date
    )
    
    if len(date_range) == 2:
        start_date, end_date = date_range
        mask = (df['order_date'] >= pd.to_datetime(start_date)) & \
               (df['order_date'] <= pd.to_datetime(end_date))
        df = df[mask]
    
    # Category filter
    categories = st.sidebar.multiselect(
        "🏷️ Categories",
        options=sorted(df['category'].unique()),
        default=df['category'].unique()
    )
    df = df[df['category'].isin(categories)]
    
    # Area filter
    areas = st.sidebar.multiselect(
        "📍 Delivery Areas",
        options=sorted(df['area'].unique()),
        default=df['area'].unique()
    )
    df = df[df['area'].isin(areas)]
    
    # Payment method filter
    payment_methods = st.sidebar.multiselect(
        "💳 Payment Methods",
        options=sorted(df['payment_method'].unique()),
        default=df['payment_method'].unique()
    )
    df = df[df['payment_method'].isin(payment_methods)]
    
    # KPI Section
    st.markdown("---")
    st.markdown('<h2 class="section-header">📈 Key Performance Indicators</h2>', 
                unsafe_allow_html=True)
    
    # Calculate KPIs
    total_orders = len(df)
    total_revenue = df['order_value'].sum()
    avg_order_value = df['order_value'].mean()
    avg_delivery_time = df['delivery_time'].mean()
    express_delivery_pct = (df['is_express_delivery'].sum() / len(df)) * 100
    on_time_delivery_pct = (df['is_delivered_on_time'].sum() / len(df)) * 100
    avg_rating = df['customer_rating'].mean()
    total_discount = df['discount'].sum()
    
    # Display KPIs in columns
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Orders", f"{total_orders:,}")
        st.metric("Express Delivery", f"{express_delivery_pct:.1f}%")
    
    with col2:
        st.metric("Total Revenue", f"₹{total_revenue:,.0f}")
        st.metric("On-time Delivery", f"{on_time_delivery_pct:.1f}%")
    
    with col3:
        st.metric("Avg Order Value", f"₹{avg_order_value:.2f}")
        st.metric("Total Discount", f"₹{total_discount:,.0f}")
    
    with col4:
        st.metric("Avg Delivery Time", f"{avg_delivery_time:.1f} min")
        st.metric("Avg Rating", f"{avg_rating:.1f} ⭐" if not pd.isna(avg_rating) else "N/A")
    
    # Visualizations
    st.markdown("---")
    st.markdown('<h2 class="section-header">📊 Data Visualizations</h2>', 
                unsafe_allow_html=True)
    
    # First row of charts
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📦 Orders by Category")
        category_orders = df['category'].value_counts()
        
        fig = px.pie(
            values=category_orders.values,
            names=category_orders.index,
            hole=0.4,
            color_discrete_sequence=px.colors.qualitative.Set3
        )
        fig.update_traces(textposition='inside', textinfo='percent+label')
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("💰 Revenue by Category")
        category_revenue = df.groupby('category')['order_value'].sum().sort_values(ascending=False)
        
        fig = px.bar(
            x=category_revenue.index,
            y=category_revenue.values,
            color=category_revenue.values,
            color_continuous_scale='Viridis',
            labels={'x': 'Category', 'y': 'Revenue (₹)'}
        )
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    
    # Second row of charts
    col3, col4 = st.columns(2)
    
    with col3:
        st.subheader("⏱️ Delivery Performance by Area")
        area_performance = df.groupby('area').agg({
            'delivery_time': 'mean',
            'is_delivered_on_time': 'mean'
        }).round(2)
        
        fig = px.scatter(
            area_performance,
            x='delivery_time',
            y='is_delivered_on_time',
            size='delivery_time',
            color='delivery_time',
            hover_data=['is_delivered_on_time'],
            labels={
                'delivery_time': 'Avg Delivery Time (min)',
                'is_delivered_on_time': 'On-time Delivery Rate'
            }
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col4:
        st.subheader("🕒 Orders by Time Slot")
        time_slot_orders = df['time_slot'].value_counts()
        
        fig = px.bar(
            x=time_slot_orders.index,
            y=time_slot_orders.values,
            color=time_slot_orders.values,
            color_continuous_scale='Plasma',
            labels={'x': 'Time Slot', 'y': 'Number of Orders'}
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Third row - Time series
    st.subheader("📈 Daily Trends")
    
    daily_stats = df.groupby('order_date').agg({
        'order_id': 'count',
        'order_value': 'sum',
        'delivery_time': 'mean'
    }).reset_index()
    
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    
    fig.add_trace(
        go.Scatter(x=daily_stats['order_date'], y=daily_stats['order_id'], 
                  name="Orders", line=dict(color='blue'), fill='tozeroy'),
        secondary_y=False,
    )
    
    fig.add_trace(
        go.Scatter(x=daily_stats['order_date'], y=daily_stats['order_value'], 
                  name="Revenue", line=dict(color='red')),
        secondary_y=True,
    )
    
    fig.update_xaxes(title_text="Date")
    fig.update_yaxes(title_text="Number of Orders", secondary_y=False)
    fig.update_yaxes(title_text="Revenue (₹)", secondary_y=True)
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Fourth row - Additional insights
    col5, col6 = st.columns(2)
    
    with col5:
        st.subheader("💳 Payment Method Distribution")
        payment_counts = df['payment_method'].value_counts()
        
        fig = px.pie(
            values=payment_counts.values,
            names=payment_counts.index,
            color_discrete_sequence=px.colors.qualitative.Pastel
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col6:
        st.subheader("⭐ Customer Ratings")
        rating_counts = df['customer_rating'].value_counts().sort_index()
        
        fig = px.bar(
            x=rating_counts.index,
            y=rating_counts.values,
            color=rating_counts.values,
            color_continuous_scale='Greens',
            labels={'x': 'Rating', 'y': 'Count'}
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Data Explorer Section
    st.markdown("---")
    st.markdown('<h2 class="section-header">🔍 Data Explorer</h2>', 
                unsafe_allow_html=True)
    
    # Show raw data
    if st.checkbox("📋 Show Raw Data"):
        st.dataframe(df, use_container_width=True)
        
        # Download button
        csv = df.to_csv(index=False)
        st.download_button(
            label="📥 Download Filtered Data",
            data=csv,
            file_name=f"blinkit_data_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv"
        )
    
    # Summary statistics
    if st.checkbox("📊 Show Summary Statistics"):
        st.subheader("Statistical Summary")
        st.dataframe(df.describe(), use_container_width=True)

if __name__ == "__main__":
    main()