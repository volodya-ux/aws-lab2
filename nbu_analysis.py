import requests
import pandas as pd
import matplotlib.pyplot as plt
import boto3

print("Завантаження даних з НБУ...")
url_usd = "https://bank.gov.ua/NBU_Exchange/exchange_site?start=20220101&end=20221231&valcode=usd&sort=exchangedate&order=asc&json"
url_eur = "https://bank.gov.ua/NBU_Exchange/exchange_site?start=20220101&end=20221231&valcode=eur&sort=exchangedate&order=asc&json"

data_usd = requests.get(url_usd).json()
data_eur = requests.get(url_eur).json()

print(f"USD записів: {len(data_usd)}, EUR записів: {len(data_eur)}")

df_usd = pd.DataFrame(data_usd)
df_eur = pd.DataFrame(data_eur)

df_usd.to_csv('nbu_usd_2022.csv', index=False)
df_eur.to_csv('nbu_eur_2022.csv', index=False)
print("CSV файли створено")

bucket_name = 'volodya-lab'
s3 = boto3.client('s3')
s3.upload_file('nbu_usd_2022.csv', bucket_name, 'nbu_usd_2022.csv')
s3.upload_file('nbu_eur_2022.csv', bucket_name, 'nbu_eur_2022.csv')
print(f"Файли завантажено на S3 бакет: {bucket_name}")

s3.download_file(bucket_name, 'nbu_usd_2022.csv', 'temp_usd.csv')
s3.download_file(bucket_name, 'nbu_eur_2022.csv', 'temp_eur.csv')

df_usd_s3 = pd.read_csv('temp_usd.csv')
df_eur_s3 = pd.read_csv('temp_eur.csv')

df_usd_s3['exchangedate'] = pd.to_datetime(df_usd_s3['exchangedate'], format='%d.%m.%Y')
df_eur_s3['exchangedate'] = pd.to_datetime(df_eur_s3['exchangedate'], format='%d.%m.%Y')

plt.figure(figsize=(14, 6))
plt.plot(df_usd_s3['exchangedate'], df_usd_s3['rate'], label='USD', color='green', linewidth=1.5)
plt.plot(df_eur_s3['exchangedate'], df_eur_s3['rate'], label='EUR', color='blue', linewidth=1.5)
plt.title('Курс гривні щодо USD та EUR (2022)')
plt.xlabel('Дата')
plt.ylabel('Курс (грн)')
plt.legend()
plt.grid(True)
plt.xticks(rotation=45)
plt.tight_layout()

plt.savefig('currency_chart_2022.png', dpi=150)
s3.upload_file('currency_chart_2022.png', bucket_name, 'currency_chart_2022.png')
print("Графік збережено та завантажено на S3!")

plt.show()