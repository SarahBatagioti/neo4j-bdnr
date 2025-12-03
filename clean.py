from neo4j import GraphDatabase

uri = "neo4j+s://a9d63437.databases.neo4j.io"
user = "neo4j"
password = "5F2XfZUcc4AzIF3JvYNvh1r4vZFgUiSo_gOpCvDxjSI"

driver = GraphDatabase.driver(uri, auth=(user, password))

def clear_database(driver):
    query = "MATCH (n) DETACH DELETE n"
    with driver.session() as session:
        session.run(query)
    print("Database cleaned: all nodes and relationships deleted.")

clear_database(driver)
driver.close()
