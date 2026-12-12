import pandas as pd
import re
import os

input_file = r"pandas\amazon_sales_data_uncleaned.csv"

df = pd.read_csv(input_file)

print("Original Shape:", df.shape)

cleaned_df = df.copy()

cleaned_df.drop(columns=["image_url", "product_url"], inplace=True, errors="ignore")


def clean_rating(value):
    if pd.isna(value):
        return pd.NA

    match = re.search(r"\d+(?:\.\d+)?", str(value))

    if match:
        return float(match.group())

    return pd.NA


cleaned_df["Rating"] = (
    cleaned_df["Rating"]
    .apply(clean_rating)
)


def clean_monthly_sales(value):
    if pd.isna(value):
        return pd.NA

    value = str(value).strip().upper()

    match = re.search(r"(\d+(?:\.\d+)?)\s*(K)?", value)

    if match:
        number = float(match.group(1))

        if match.group(2) == "K":
            number *= 1000

        return int(number)

    return pd.NA


cleaned_df["bought_in_last_month"] = (
    cleaned_df["bought_in_last_month"]
    .apply(clean_monthly_sales)
    .astype("Int64")
)


cleaned_df["Number_of_reviews"] = pd.to_numeric(
    cleaned_df["Number_of_reviews"]
    .astype("string")
    .str.replace(",", "", regex=False),
    errors="coerce"
).astype("Int64")


def clean_price(value):

    if pd.isna(value):
        return float("nan")

    if isinstance(value, (int, float)):
        return float(value)

    value = str(value).strip()

    match = re.search(
        r"\$\s*([\d,]+(?:\.\d+)?)",
        value
    )

    if match:
        return float(match.group(1).replace(",", ""))

    if re.fullmatch(r"[\d,]+(?:\.\d+)?", value):
        return float(value.replace(",", ""))

    return float("nan")


price_columns = [
    "Current/discounted_price",
    "Price_on_variant",
    "Listed_price"
]

for column in price_columns:

    cleaned_df[column] = (
        cleaned_df[column]
        .apply(clean_price)
        .astype("float64")
    )


cleaned_df["Final_Price"] = (
    cleaned_df["Current/discounted_price"]
    .combine_first(cleaned_df["Price_on_variant"])
    .combine_first(cleaned_df["Listed_price"])
)


cleaned_df["Brand"] = (
    cleaned_df["Title"]
    .astype("string")
    .str.strip()
    .str.extract(r"^(\S+)")[0]
)


cleaned_df["Price_Tier"] = pd.cut(
    cleaned_df["Final_Price"],
    bins=[
        -float("inf"),
        50,
        200,
        float("inf")
    ],
    labels=[
        "Low",
        "Medium",
        "High"
    ],
    right=False
)


cleaned_df["Discount_Status"] = (
    cleaned_df["Current/discounted_price"]
    .notna()
    .map({
        True: "Discounted",
        False: "Regular"
    })
)


cleaned_df["is_best_seller"] = (
    cleaned_df["is_best_seller"]
    .replace({
        "Best Seller": "Yes",
        "No Badge": "No"
    })
)


cleaned_df["is_sponsored"] = (
    cleaned_df["is_sponsored"]
    .replace({
        "Sponsored": "Yes",
        "Organic": "No"
    })
)


text_columns = cleaned_df.select_dtypes(
    include=["object", "string"]
).columns

for column in text_columns:

    cleaned_df[column] = cleaned_df[column].apply(
        lambda x: x.strip() if isinstance(x, str) else x
    )

    cleaned_df[column] = cleaned_df[column].replace(
        r"^\s*$",
        pd.NA,
        regex=True
    )


cleaned_df.dropna(
    subset=["Title"],
    inplace=True
)


cleaned_df.loc[
    ~cleaned_df["Rating"].between(0, 5),
    "Rating"
] = pd.NA


cleaned_df["bought_in_last_month"] = (
    cleaned_df["bought_in_last_month"].fillna(
        cleaned_df["bought_in_last_month"].median()
    )
)


categorical_columns = [
    "buy_box_availability",
    "delivery_details",
    "sustainability_badges"
]

for column in categorical_columns:

    cleaned_df[column] = (
        cleaned_df[column].fillna("Not Specified")
    )


cleaned_df["Current/discounted_price"] = (
    cleaned_df["Current/discounted_price"]
    .fillna(cleaned_df["Final_Price"])
)


cleaned_df.drop_duplicates(inplace=True)


output_file = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "Amazon_Cleaned_Pandas.xlsx"
)

cleaned_df.to_excel(
    output_file,
    index=False
)


print("\n========== CLEANING REPORT ==========")

print("\nOriginal Shape:")
print(df.shape)

print("\nCleaned Shape:")
print(cleaned_df.shape)

print("\nRemoved Rows:")
print(len(df) - len(cleaned_df))

print("\nRemaining Missing Values:")
print(cleaned_df.isnull().sum())

print("\nTotal Missing Values:")
print(cleaned_df.isnull().sum().sum())

print("\nRemaining Duplicates:")
print(cleaned_df.duplicated().sum())

print("\nFinal Data Types:")
print(cleaned_df.dtypes)

print("\nCleaning Completed Successfully!")

print("\nFile Saved At:")
print(output_file)

print("\nFile Exists:")
print(os.path.exists(output_file))

