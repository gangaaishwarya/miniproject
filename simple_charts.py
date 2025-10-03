import matplotlib.pyplot as plt
import pandas as pd
from datetime import datetime, timedelta

def create_weekly_chart():
    """Create a simple bar chart of weekly usage"""
    # Sample data - replace with your actual data
    days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    bookings = [25, 30, 28, 35, 32, 40, 15]  # Example numbers
    
    plt.figure(figsize=(12, 6))
    plt.bar(days, bookings, color=['#ff9999', '#66b3ff', '#99ff99', '#ffcc99', '#ff99cc', '#c299ff', '#99ffcc'])
    plt.title('Weekly EV Charging Bookings', fontsize=16, fontweight='bold')
    plt.ylabel('Number of Bookings', fontweight='bold')
    plt.xticks(rotation=45)
    plt.tight_layout()
    
    # Save the chart
    plt.savefig('static/images/weekly_chart.png')
    print("Weekly chart created!")

def create_hourly_chart():
    """Create a chart showing peak hours"""
    hours = [f'{h}:00' for h in range(24)]
    # Example data - morning, afternoon, evening peaks
    usage = [5, 3, 2, 1, 2, 5, 15, 20, 18, 15, 12, 10, 
             8, 7, 10, 15, 25, 30, 28, 22, 18, 15, 10, 7]
    
    plt.figure(figsize=(14, 6))
    plt.plot(hours, usage, marker='o', linewidth=2, markersize=4)
    plt.title('Hourly Charging Station Usage', fontsize=16, fontweight='bold')
    plt.ylabel('Number of Vehicles', fontweight='bold')
    plt.xlabel('Time of Day', fontweight='bold')
    plt.xticks(rotation=45)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    
    plt.savefig('static/images/hourly_chart.png')
    print("Hourly chart created!")

# Run this when you want to create charts
if __name__ == "__main__":
    create_weekly_chart()
    create_hourly_chart()