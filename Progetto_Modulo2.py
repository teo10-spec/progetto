import pandas as pd
import glob
import os

JSON_DIR = "./data_local/json"

files = glob.glob(os.path.join(JSON_DIR, "*.jsonl"))

totale_generale = 0

for file in files:

    df = pd.read_json(file, lines=True)

    totale_file = df["amount"].sum()

    totale_generale += totale_file

    print(f"File: {file} - Totale: {totale_file:.2f}")

print(f"Totale generale: {totale_generale:.2f}")

import dask.dataframe as dd 
ddf = dd.read_json(
    "./data_local/json/*.jsonl",
    lines=True
)

media_pagamenti = ddf.groupby("payment_type")["amount"].mean()

risultato = media_pagamenti.compute()

print(risultato)


from pyspark.sql import SparkSession

# Inizializzazione SparkSession
spark = SparkSession.builder \
    .appName("ETL_Vendite") \
    .master("local[*]") \
    .getOrCreate()

# EXTRACT
transactions = spark.read.parquet(
    "./data_local/parquet/transactions_batch_*.parquet"
)

products = spark.read.parquet(
    "./data_local/parquet/products.parquet"
)

regions = spark.read.parquet(
    "./data_local/parquet/regions.parquet"
)

# TRANSFORM
df_join = transactions.join(
    products, on="product_id", how="inner"
)

df_join = df_join.join(
    regions, on="region_id", how="inner"
)

df_final = df_join.select(
    "transaction_id",
    "region_name",
    "category",
    "amount",
    "year"
)

df_final.show(10)

# LOAD
df_final.write \
    .mode("overwrite") \
    .partitionBy("year") \
    .parquet("./data_local/processed_sales")

print("Pipeline ETL completata")

spark.stop()



import matplotlib.pyplot as plt

# Raggruppamento per categoria
fatturato = df_final.groupBy("category").sum("amount")

# Conversione da PySpark a Pandas
df_report = fatturato.toPandas()

# Creazione del grafico
plt.figure(figsize=(10, 6))

plt.bar(
    df_report["category"],
    df_report["sum(amount)"]
)

plt.title("Fatturato per categoria")
plt.xlabel("Categoria")
plt.ylabel("Fatturato")

plt.tight_layout()

# Salvataggio del grafico
plt.savefig("fatturato_per_categoria.png")

# Visualizzazione
plt.show()

spark.stop()

