import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime

class BlinkitAnalyzer:
    def __init__(self, data_path='blinkit_data.csv'):
        self.df = pd.read_csv(data_path)
        self.df['order_datetime'] = pd.to_datetime(self.df['order_datetime'])
        self.df['order_date'] = pd.to_datetime(self.df['order_date'])
    
    def get_summary_stats(self):
        """Get comprehensive summary statistics"""
        stats = {
            'total_orders': len(self.df),
            'total_revenue': self.df['order_value'].sum(),
            'avg_order_value': self.df['order_value'].mean(),
            'avg_delivery_time': self.df['delivery_time'].mean(),
            'total_items_sold': self.df['items_count'].sum(),
            'express_delivery_rate': (self.df['is_express_delivery'].sum() / len(self.df)) * 100,
            'on_time_delivery_rate': (self.df['is_delivered_on_time'].sum() / len(self.df)) * 100,
            'avg_rating': self.df['customer_rating'].mean()
        }
        return stats
    
    def category_analysis(self):
        """Analyze performance by category"""
        category_stats = self.df.groupby('category').agg({
            'order_id': 'count',
            'order_value': ['sum', 'mean'],
            'delivery_time': 'mean',
            'items_count': 'mean',
            'customer_rating': 'mean'
        }).round(2)
        
        category_stats.columns = ['order_count', 'total_revenue', 'avg_order_value', 
                                'avg_delivery_time', 'avg_items', 'avg_rating']
        return category_stats
    
    def time_analysis(self):
        """Analyze trends over time"""
        daily_stats = self.df.groupby('order_date').agg({
            'order_id': 'count',
            'order_value': 'sum',
            'delivery_time': 'mean'
        }).reset_index()
        
        return daily_stats
    
    def area_analysis(self):
        """Analyze performance by area"""
        area_stats = self.df.groupby('area').agg({
            'order_id': 'count',
            'order_value': 'sum',
            'delivery_time': 'mean',
            'customer_rating': 'mean'
        }).round(2)
        
        area_stats.columns = ['order_count', 'total_revenue', 'avg_delivery_time', 'avg_rating']
        return area_stats

def create_static_visualizations():
    """Create static matplotlib visualizations"""
    analyzer = BlinkitAnalyzer()
    
    # Set style
    plt.style.use('default')
    fig, axes = plt.subplots(2, 2, figsize=(15, 12))
    
    # 1. Category-wise orders
    category_orders = analyzer.df['category'].value_counts()
    axes[0,0].bar(category_orders.index, category_orders.values, color='skyblue')
    axes[0,0].set_title('Orders by Category', fontsize=14, fontweight='bold')
    axes[0,0].tick_params(axis='x', rotation=45)
    
    # 2. Delivery time by area
    area_delivery = analyzer.df.groupby('area')['delivery_time'].mean().sort_values()
    axes[0,1].barh(area_delivery.index, area_delivery.values, color='lightgreen')
    axes[0,1].set_title('Average Delivery Time by Area', fontsize=14, fontweight='bold')
    
    # 3. Time slot distribution
    time_slot_orders = analyzer.df['time_slot'].value_counts()
    axes[1,0].pie(time_slot_orders.values, labels=time_slot_orders.index, autopct='%1.1f%%')
    axes[1,0].set_title('Orders by Time Slot', fontsize=14, fontweight='bold')
    
    # 4. Revenue trend
    daily_revenue = analyzer.time_analysis()
    axes[1,1].plot(daily_revenue['order_date'], daily_revenue['order_value'], 
                   color='coral', linewidth=2)
    axes[1,1].set_title('Daily Revenue Trend', fontsize=14, fontweight='bold')
    axes[1,1].tick_params(axis='x', rotation=45)
    
    plt.tight_layout()
    plt.savefig('blinkit_static_analysis.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    return fig

if __name__ == "__main__":
    analyzer = BlinkitAnalyzer()
    
    print("📊 BLINKIT DATA ANALYSIS REPORT")
    print("=" * 50)
    
    stats = analyzer.get_summary_stats()
    print(f"\n📈 SUMMARY STATISTICS:")
    for key, value in stats.items():
        if 'revenue' in key or 'value' in key:
            print(f"  {key.replace('_', ' ').title()}: ₹{value:,.2f}")
        elif 'rate' in key:
            print(f"  {key.replace('_', ' ').title()}: {value:.1f}%")
        elif 'time' in key:
            print(f"  {key.replace('_', ' ').title()}: {value:.1f} min")
        else:
            print(f"  {key.replace('_', ' ').title()}: {value:,.0f}")
    
    print(f"\n🏆 TOP PERFORMING CATEGORIES:")
    category_stats = analyzer.category_analysis()
    print(category_stats.sort_values('total_revenue', ascending=False).head())
    
    print(f"\n📍 AREA PERFORMANCE:")
    area_stats = analyzer.area_analysis()
    print(area_stats.sort_values('order_count', ascending=False).head())
    
    # Create visualizations
    print(f"\n🖼️ Creating static visualizations...")
    create_static_visualizations()
    print("✅ Visualizations saved as 'blinkit_static_analysis.png'")