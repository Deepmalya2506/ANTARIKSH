import boto3
from pathlib import Path
import os

class S3Manager:
    def __init__(self, bucket_name: str, region: str = None): #type: ignore
        self.bucket = bucket_name
        self.s3 = boto3.client("s3", region_name=region)

    def list_files(self, prefix: str):
        paginator = self.s3.get_paginator("list_objects_v2")
        pages = paginator.paginate(Bucket=self.bucket, Prefix=prefix)

        keys = []
        for page in pages:
            for obj in page.get("Contents", []):
                if not obj["Key"].endswith("/"):
                    keys.append(obj["Key"])
        return keys

    def download_file(self, s3_key: str, local_path: str):
        os.makedirs(Path(local_path).parent, exist_ok=True)
        self.s3.download_file(self.bucket, s3_key, local_path)

    def upload_file(self, local_path: str, s3_key: str):
        self.s3.upload_file(local_path, self.bucket, s3_key)

    def generate_presigned_url(self, s3_key: str, expires=3600):
        return self.s3.generate_presigned_url(
            ClientMethod="get_object",
            Params={"Bucket": self.bucket, "Key": s3_key},
            ExpiresIn=expires
        )
