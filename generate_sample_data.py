import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# Генерация тестовых данных
np.random.seed(42)
dates = pd.date_range(start='2023-01-01', end='2023-12-31', freq='D')
categories = ['Зарплата', 'Аренда', 'Маркетинг', 'Закупки', 'Транспорт', 'IT', 'Прочее']

data = []
for date in dates:
    for category in categories:
        revenue = np.random.randint(1000, 5000)
        expenses = np.random.randint(500, 3000)
        profit = revenue - expenses
        
        data.append({
            'date': date,
            'category': category,
            'revenue': revenue,
            'expenses': expenses,
            'profit': profit
        })

df = pd.DataFrame(data)
df.to_csv('financial_data_2023.csv', index=False)
print("✅ Тестовые данные сохранены в financial_data_2023.csv")
print(f"📊 Строк: {len(df)}")
print(f"📅 Период: {df['date'].min()} - {df['date'].max()}")