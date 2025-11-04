import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

class BlinkitDataGenerator:
    def __init__(self, seed=42):
        np.random.seed(seed)
        random.seed(seed)
        
        self.categories = ['Groceries', 'Electronics', 'Personal Care', 'Snacks & Beverages', 
                          'Home & Kitchen', 'Medicines', 'Baby Care', 'Pet Supplies']
        
        self.areas = ['South Delhi', 'North Delhi', 'East Delhi', 'West Delhi', 'Central Delhi',
                     'Gurgaon', 'Noida', 'Faridabad', 'Ghaziabad']
        
        self.payment_methods = ['Credit Card', 'Debit Card', 'UPI', 'Cash on Delivery', 'Wallet']
        
        self.products = {
            'Groceries': ['Milk', 'Bread', 'Eggs', 'Rice', 'Vegetables', 'Fruits', 'Cheese', 'Yogurt'],
            'Electronics': ['Phone Charger', 'Earphones', 'Power Bank', 'USB Cable', 'Adapter'],
            'Personal Care': ['Shampoo', 'Soap', 'Toothpaste', 'Face Wash', 'Deodorant'],
            'Snacks & Beverages': ['Chips', 'Biscuits', 'Soft Drinks', 'Chocolate', 'Juice'],
            'Home & Kitchen': ['Detergent', 'Dish Soap', 'Tissue Paper', 'Cleaner', 'Sponges'],
            'Medicines': ['Pain Relief', 'Cold Medicine', 'Vitamins', 'First Aid', 'Antiseptic'],
            'Baby Care': ['Diapers', 'Baby Food', 'Baby Wipes', 'Baby Soap', 'Powder'],
            'Pet Supplies': ['Pet Food', 'Litter', 'Toys', 'Shampoo', 'Treats']
        }
    
    def generate_data(self, num_records=5000):
        """Generate synthetic Blinkit delivery data"""
        data = []
        
        for i in range(num_records):
            order_date = datetime(2024, 1, 1) + timedelta(days=random.randint(0, 364))
            order_time = order_date + timedelta(hours=random.randint(0, 23), 
                                              minutes=random.randint(0, 59))
            
            category = random.choice(self.categories)
            product = random.choice(self.products[category])
            area = random.choice(self.areas)
            
            # Price based on category
            if category == 'Electronics':
                order_value = round(np.random.uniform(500, 20000), 2)
            elif category == 'Groceries':
                order_value = round(np.random.uniform(200, 5000), 2)
            else:
                order_value = round(np.random.uniform(100, 3000), 2)
            
            # Delivery time based on area and time
            current_hour = order_time.hour
            if current_hour < 6:
                time_slot = 'Late Night (12AM-6AM)'
                delivery_time = round(np.random.uniform(30, 90), 2)
            elif current_hour < 12:
                time_slot = 'Morning (6AM-12PM)'
                delivery_time = round(np.random.uniform(15, 45), 2)
            elif current_hour < 18:
                time_slot = 'Afternoon (12PM-6PM)'
                delivery_time = round(np.random.uniform(20, 60), 2)
            else:
                time_slot = 'Evening (6PM-12AM)'
                delivery_time = round(np.random.uniform(25, 75), 2)
            
            # Items count
            items_count = random.randint(1, 15)
            
            # Delivery fee
            delivery_fee = 0 if order_value > 499 else random.choice([29, 39, 49])
            
            # Customer rating
            rating = random.choices([1, 2, 3, 4, 5, None], 
                                  weights=[0.02, 0.03, 0.1, 0.2, 0.6, 0.05])[0]
            
            # Discount
            discount = round(random.uniform(0, order_value * 0.3), 2)
            
            data.append({
                'order_id': f'BLK{10000 + i}',
                'order_date': order_date.date(),
                'order_time': order_time.time(),
                'order_datetime': order_time,
                'category': category,
                'product': product,
                'order_value': order_value,
                'discount': discount,
                'final_amount': order_value - discount,
                'delivery_time': delivery_time,
                'area': area,
                'time_slot': time_slot,
                'items_count': items_count,
                'delivery_fee': delivery_fee,
                'payment_method': random.choice(self.payment_methods),
                'customer_rating': rating,
                'is_express_delivery': random.choice([True, False]),
                'is_delivered_on_time': random.choices([True, False], weights=[0.85, 0.15])[0]
            })
        
        df = pd.DataFrame(data)
        return df
    
    def save_data(self, df, filename='blinkit_data.csv'):
        """Save generated data to CSV file"""
        df.to_csv(filename, index=False)
        return filename

def main():
    generator = BlinkitDataGenerator()
    
    print("🚀 Generating Blinkit delivery data...")
    df = generator.generate_data(5000)
    
    print(f"✅ Generated {len(df)} records")
    print("\n📊 Dataset Info:")
    print(f"Shape: {df.shape}")
    print(f"Date Range: {df['order_date'].min()} to {df['order_date'].max()}")
    print(f"Total Revenue: ₹{df['order_value'].sum():,.2f}")
    
    print("\n📈 Category-wise Summary:")
    category_summary = df.groupby('category').agg({
        'order_id': 'count',
        'order_value': ['sum', 'mean']
    }).round(2)
    print(category_summary)
    
    # Save data
    filename = generator.save_data(df)
    print(f"\n💾 Data saved to: {filename}")
    
    return df

if __name__ == "__main__":
    main()