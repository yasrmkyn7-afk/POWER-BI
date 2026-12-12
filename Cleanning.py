import pandas as pd
import re
import os
import numpy as np

input_file = r"pandas\amazon_sales_data_uncleaned.csv"

df = pd.read_csv(input_file)

copy = df


pd.set_option("display.max_rows",None)
pd.set_option("display.max_columns",None)
pd.set_option("display.width",None)

# print("Original Shape:", df.shape)
# print("Original Shape:", df.info)
# print("Original Shape:", df.describe())

print("Title: ", copy["Title"].duplicated().sum())
print("NULL: ", copy["Title"].isna().sum())



print("Listed Price: ", copy["Listed_price"].duplicated().sum())
print("NULL: ", copy["Listed_price"].isna().sum())



print("Number_of_reviews: ", copy["Number_of_reviews"].duplicated().sum())
print("NULL: ", copy["Number_of_reviews"].isna().sum())


print("bought_in_last_month: ", copy["bought_in_last_month"].duplicated().sum())
print("NULL: ", copy["bought_in_last_month"].isna().sum())



copy["is_sponsored"] = (
    copy["is_sponsored"]
    .replace({
        "Sponsored": "Yes",
        "Organic": "No"
    })
)



print("is_best_seller: ", copy["is_best_seller"].duplicated().sum())
print("NULL: ", copy["is_best_seller"].isna().sum()) 
print("NULL: ", copy["is_best_seller"].mode()) 
copy["is_best_seller"] = (
    copy["is_best_seller"]
    .replace({
        "Best Seller": "Yes",
        "No Badge": "No",
        "Amazon's": "No"
    })
)

# copy["is_best_seller"] = (
#     copy["is_best_seller"].replace({"amazon's": copy["is_best_seller"].fillna(
#         copy["bought_in_last_month"].mode())})
# )

print(copy["is_best_seller"])