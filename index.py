import os
import sys
from dotenv import load_dotenv
from langchain_core.documents import Document
from aws_service import read_file_from_s3
from openai_service import create_openai_client
from langchain_text_splitters import RecursiveCharacterTextSplitter

# Step 1: Load environment variables from .env file
load_dotenv()
bucket_name = os.getenv("S3_BUCKET_NAME")
file_key = os.getenv("S3_FILE_KEY")

# Step 2: Initialize OpenAI client with the API key from environment variables
def main():
    if not bucket_name or not file_key:
        raise RuntimeError("Missing S3 config. Set S3_BUCKET_NAME and S3_FILE_KEY in .env")

    _client = create_openai_client()
    _ = _client

    file_content = read_file_from_s3(bucket_name, file_key)
    print(f"Successfully read {len(file_content)} characters from s3://{bucket_name}/{file_key}")

#Step 3: Chunk the file content into smaller pieces for processing
    print("\n--- Strategy 2: Recursive Character Splitting ---")

    recursive_splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,      # Max characters per chunk
        chunk_overlap=50,    # 50 char overlap (~17%)
        # Separators tried in ORDER - most specific first!
        separators=[
            "\n\n",  # 1st: Paragraph breaks (best split point)
            "\n",    # 2nd: Line breaks
            ". ",    # 3rd: Sentence boundaries
            " "      # 4th: Word boundaries (last resort for text)
        ]
    )
    document = Document(page_content=file_content, metadata={})
    recursive_chunks = recursive_splitter.split_documents(document)

    print(f"✓ Created {len(recursive_chunks)} chunks")
    print(f"  Tries to split on paragraph/sentence boundaries")
    print(f"  Sample chunk: {recursive_chunks[0].page_content[:100]}...")

if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"Error: {exc}")
        sys.exit(1)
