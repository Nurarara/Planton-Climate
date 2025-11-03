from google.cloud import storage

client = storage.Client.from_service_account_json(
    r"C:/Users/Rounak/OneDrive/Desktop/untitledX/config/planton-bigquery-key.json"
)

bucket = client.bucket("planton-global-data")
blob = bucket.blob("summary/test_upload.csv")

data = blob.download_as_text()
print("✅ File content preview:\n")
print(data[:500])
