from google.cloud import storage

# Initialize client (it will use your GOOGLE_APPLICATION_CREDENTIALS key)
client = storage.Client()

# Bucket name
bucket_name = "planton-global-data"
bucket = client.bucket(bucket_name)

# Path to your local file
local_path = 'C:/Users/Rounak/Downloads/exported-data.csv'

# Destination path inside bucket
destination_blob_name = "summary/test_upload.csv"

# Upload the file
blob = bucket.blob(destination_blob_name)
blob.upload_from_filename(local_path)

print(f"✅ Uploaded {local_path} to gs://{bucket_name}/{destination_blob_name}")
