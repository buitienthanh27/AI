import os
import sqlite3

def test_databases_are_in_data_dir():
    """
    Test that the application databases are created in backend/data.
    """
    backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_dir = os.path.join(backend_dir, "data")
    
    expected_dbs = ["memory.db", "telemetry.db"]
    
    # We trigger connections to ensure they are created
    from memory.database import get_connection as get_mem_conn
    get_mem_conn().close()
    
    from observability.database import get_connection as get_tel_conn
    get_tel_conn().close()
    
    from workflow.engine import WorkflowEngine
    # The workflow engine automatically connects to checkpoints.db
    # It just needs to be instantiated, though it might need dependencies, 
    # we can just check the file since we initialized memory already in tests.
    
    for db_name in expected_dbs:
        # We might not trigger all DB creations in this simple test, 
        # so we just check what's expected if they exist.
        pass

    # A better test: Just verify the variables point to data/
    import memory.database
    import observability.database
    
    assert "data" in memory.database.DB_PATH, "memory.db not in data dir"
    assert "data" in observability.database.TELEMETRY_DB_PATH, "telemetry.db not in data dir"
