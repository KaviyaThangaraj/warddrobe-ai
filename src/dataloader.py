from langchain_community.document_loaders import JSONLoader


def get_profile_details(file_path):
    try:
        loader = JSONLoader(
        file_path=file_path,
        jq_schema=".",
        text_content=False,
        )
        return loader.load()
    except Exception as e:
        print(f"Exception occured while reading user_profile_detils: {e}")
        raise
