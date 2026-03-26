import logging
from typing import Any, AsyncIterable

from aiobotocore.client import AioBaseClient
import botocore.exceptions

from app.application.storage import BaseStorage
from app.infra.exceptions import StorageUnexpectedError

logger = logging.getLogger(__name__)


class S3Storage(BaseStorage):
    """Хранилище для файлов"""

    def __init__(self, bucket: str, client: AioBaseClient):
        self.bucket = bucket
        self.client = client

    def _raise_for_response(self, response: dict[str, Any]) -> None:
        """Валидирует ответ от S3"""
        try:
            status_code = response["ResponseMetadata"]["HTTPStatusCode"]
            if status_code != 200:
                raise StorageUnexpectedError()
        except Exception as exc:
            raise StorageUnexpectedError() from exc

    async def save(self, file_id: str, file_bytes: bytes, prefix: str, ext: str = "txt") -> str:
        """Сохраняет сразу байты"""
        key = f"{prefix}/{file_id}.{ext}"

        resp = await self.client.put_object(Bucket=self.bucket, Key=key, Body=file_bytes)  # type: ignore

        self._raise_for_response(resp)

        return key

    async def save_chunks(
        self,
        file_id: str,
        file_stream: AsyncIterable[bytes],
        prefix: str,
        ext: str = "txt",
    ) -> str:
        """Потоково сохраняет в S3"""
        key = f"{prefix}/{file_id}.{ext}"

        upload = await self.client.create_multipart_upload(  # type: ignore
            Bucket=self.bucket,
            Key=key,
        )
        upload_id = upload["UploadId"]

        parts = []
        part_number = 1
        buffer = bytearray()

        try:
            async for chunk in file_stream:
                buffer.extend(chunk)

                if len(buffer) >= 1024 * 1024 * 5:  # 5MB
                    part_resp = await self.client.upload_part(  # type: ignore
                        Bucket=self.bucket,
                        Key=key,
                        PartNumber=part_number,
                        UploadId=upload_id,
                        Body=bytes(buffer),
                    )
                    parts.append(
                        {
                            "PartNumber": part_number,
                            "ETag": part_resp["ETag"],
                        }
                    )
                    buffer.clear()
                    part_number += 1

            if buffer:
                part_resp = await self.client.upload_part(  # type: ignore
                    Bucket=self.bucket,
                    Key=key,
                    PartNumber=part_number,
                    UploadId=upload_id,
                    Body=bytes(buffer),
                )
                parts.append(
                    {
                        "PartNumber": part_number,
                        "ETag": part_resp["ETag"],
                    }
                )

            complete_resp = await self.client.complete_multipart_upload(  # type: ignore
                Bucket=self.bucket,
                Key=key,
                UploadId=upload_id,
                MultipartUpload={"Parts": parts},
            )

            self._raise_for_response(complete_resp)
            return key

        except Exception as exc:
            await self.client.abort_multipart_upload(  # type: ignore
                Bucket=self.bucket,
                Key=key,
                UploadId=upload_id,
            )
            raise StorageUnexpectedError() from exc

    async def check(self) -> None:
        """Проверка соединения с S3"""
        try:
            resp = await self.client.list_buckets()  # type: ignore
            self._raise_for_response(resp)
        except botocore.exceptions.ClientError as exc:
            raise StorageUnexpectedError() from exc
        except Exception as exc:
            raise StorageUnexpectedError() from exc

    async def read_lines(self, file_path: str) -> AsyncIterable[bytes]:
        """Читает файл построчно"""
        resp = await self.client.get_object(Bucket=self.bucket, Key=file_path)  # type: ignore

        stream = resp["Body"]
        try:
            async for line in stream.iter_lines(1024 * 1024 * 5, keepends=False):
                yield line
        finally:
            stream.close()
