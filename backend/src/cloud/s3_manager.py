import boto3
from pathlib import Path
from botocore.exceptions import ClientError


class S3Manager:
    def __init__(self, bucket: str, region: str):
        self.bucket = bucket
        self.s3 = boto3.client("s3", region_name=region)

    # ---------- CORE ----------
    def download(self, s3_key: str, local_path: Path):
        local_path.parent.mkdir(parents=True, exist_ok=True)
        self.s3.download_file(self.bucket, s3_key, str(local_path))

    def exists(self, s3_key: str) -> bool:
        try:
            self.s3.head_object(Bucket=self.bucket, Key=s3_key)
            return True
        except ClientError:
            return False

    # ---------- INDEXING SUPPORT ----------
    def list_files(self, prefix: str):
        paginator = self.s3.get_paginator("list_objects_v2")
        pages = paginator.paginate(Bucket=self.bucket, Prefix=prefix)

        keys = []
        for page in pages:
            for obj in page.get("Contents", []):
                key = obj["Key"]
                if not key.endswith("/"):
                    keys.append(key)
        return keys
