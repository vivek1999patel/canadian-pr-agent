import sys
import logging
from typing import List, Dict
from app.utils.data_utils.data_utils import read_json_file
from app.components.data_ingestion import (
    create_weaviate_collection,
    ingest_program_into_weaviate,
)

logger = logging.getLogger(__name__)

PROGRAM_JSON_DATA_BASEPATH = (
    "../../data/extracted_program_json_data/pr_programs_data.json"
)


def insert_data() -> Dict[str, int]:
    """
    PR data ingestion pipeline (sequential processing).

    1. Setup Weaviate schema
    2. Load JSON programs
    3. Ingest one-by-one with error tracking
    4. Return stats

    Returns:
        {"success": 23, "failed": 2, "total": 25}
    """

    logger.info("START PR Programs → Weaviate Pipeline")

    success_count = 0
    failed_programs = []

    try:
        logger.info("1. Setting up Weaviate schema...")
        create_weaviate_collection()

        logger.info("2. Loading PR programs JSON...")
        pr_program_json_data: List[Dict] = read_json_file(PROGRAM_JSON_DATA_BASEPATH)
        total = len(pr_program_json_data)
        logger.info(f"Loaded {total} programs")

        if total == 0:
            raise ValueError("No programs in JSON file")

        logger.info("3. Ingesting programs to Weaviate...")
        for i, program in enumerate(pr_program_json_data, 1):
            program_name = program.get("program_name", f"Program #{i}")
            try:
                ingest_program_into_weaviate(program)
                success_count += 1
                logger.info(f"{i}/{total}: {program_name}")
            except RuntimeError as e:
                logger.warning(f"{i}/{total}: {program_name} - {e}")
                failed_programs.append(program_name)

        logger.info("PIPELINE SUMMARY")
        logger.info(f"Success: {success_count}/{total}")
        logger.info(f"Failed: {len(failed_programs)}/{total}")
        if failed_programs:
            logger.info(
                f" Failed: {failed_programs[:3]}{'...' if len(failed_programs)>3 else ''}"
            )

        if failed_programs:
            logger.warning("Pipeline partial failure")
        else:
            logger.info("All programs ingested successfully!")

        return {
            "success": success_count,
            "failed": len(failed_programs),
            "total": total,
        }

    except (ValueError, RuntimeError) as e:
        logger.exception("Pipeline critical failure")
        raise

    except Exception as e:
        logger.critical("Unexpected pipeline crash")
        raise RuntimeError("Data pipeline failed") from e


if __name__ == "__main__":
    try:
        stats = insert_data()
        logger.info(f"Pipeline complete: {stats}")
        sys.exit(0 if stats["failed"] == 0 else 1)
    except Exception as e:
        logger.critical(f"FATAL: {e}")
        sys.exit(1)
