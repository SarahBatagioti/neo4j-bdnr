from neo4j import GraphDatabase
from uuid import uuid4

class Neo4jCRUDBase:
    def __init__(self, driver):
        self.driver = driver

    def close(self):
        self.driver.close()

    def create_relationship(self, from_node, to_node, relationship_type):
        """ Creates a relationship between two nodes. """
    
        # Ensure we're getting the first label from the frozenset (labels attribute)
        from_label = next(iter(from_node.labels))  # Get the first label from the frozenset
        to_label = next(iter(to_node.labels))    # Get the first label from the frozenset

        query = f"""
        MATCH (from:{from_label} {{id: $from_id}}), (to:{to_label} {{id: $to_id}})
        MERGE (from)-[:{relationship_type}]->(to)
        """
    
        with self.driver.session() as session:
            session.run(query, from_id=from_node['id'], to_id=to_node['id'])


class Lista(Neo4jCRUDBase):
    label = "Lista"

    def insert_one(self, data):
        data['id'] = str(uuid4())

        query = f"""
        CREATE (l:{self.label} {{
            id: $id,
            list_nome: $list_nome
        }})
        RETURN l
        """
        with self.driver.session() as session:
            result = session.run(query, **data)
            return result.single()[0]

    def update_one(self, lista_id, updated_data):
        set_clauses = [f"l.{key} = ${key}" for key in updated_data]
        set_clause = ", ".join(set_clauses)

        query = f"""
        MATCH (l:{self.label} {{id: $id}})
        SET {set_clause}
        RETURN l
        """
        params = updated_data.copy()
        params['id'] = lista_id
        with self.driver.session() as session:
            result = session.run(query, **params)
            return result.single()

    def delete_one(self, lista_id):
        query = f"""
        MATCH (l:{self.label} {{id: $id}})
        DETACH DELETE l
        """
        with self.driver.session() as session:
            session.run(query, id=lista_id)

    def find(self):
        query = f"""
        MATCH (l:{self.label})
        RETURN l
        """
        with self.driver.session() as session:
            result = session.run(query)
            return [dict(record["l"]) for record in result]
        
    def find_one(self, filter_data):
        """Find one Lista node by filter_data (e.g., by id or list_nome)"""
        # Construct the query dynamically based on filter_data keys
        filter_key = list(filter_data.keys())[0]  # Get the first key from the filter_data
        filter_value = filter_data[filter_key]    # Get the corresponding value

        query = f"""
        MATCH (l:{self.label} {{{filter_key}: $filter_value}})
        RETURN l
        """
        with self.driver.session() as session:
            result = session.run(query, filter_value=filter_value)
            record = result.single()  # Get the first (and only) record
            if record:
                return record["l"]  # Return the node itself
            return None  # Return None if no record found


class Usuario(Neo4jCRUDBase):
    label = "Usuario"

    def insert_one(self, data):
        data['id'] = str(uuid4())

        query = f"""
        CREATE (u:{self.label} {{
            id: $id,
            usu_tipo: $usu_tipo,
            usu_rg_cnh: $usu_rg_cnh,
            usu_cnpj: $usu_cnpj,
            usu_nome: $usu_nome,
            usu_email: $usu_email,
            usu_senha: $usu_senha,
            usu_nickname: $usu_nickname,
            usu_imagem: $usu_imagem,
            usu_cep: $usu_cep,
            usu_numero: $usu_numero,
            usu_complemento: $usu_complemento,
            telefones: $telefones
        }})
        RETURN u
        """
        with self.driver.session() as session:
            result = session.run(query, **data)
            return result.single()[0]

    def update_one(self, usuario_id, updated_data):
        set_clauses = [f"u.{key} = ${key}" for key in updated_data]
        set_clause = ", ".join(set_clauses)

        query = f"""
        MATCH (u:{self.label} {{id: $id}})
        SET {set_clause}
        RETURN u
        """
        params = updated_data.copy()
        params['id'] = usuario_id
        with self.driver.session() as session:
            result = session.run(query, **params)
            return result.single()

    def delete_one(self, usuario_id):
        query = f"""
        MATCH (u:{self.label} {{id: $id}})
        DETACH DELETE u
        """
        with self.driver.session() as session:
            session.run(query, id=usuario_id)

    def find(self):
        query = f"""
        MATCH (u:{self.label})
        RETURN u
        """
        with self.driver.session() as session:
            result = session.run(query)
            return [dict(record["u"]) for record in result]
    

    def find_one(self, filter_data):
        """Find one Usuario node by filter_data (e.g., by id or usu_nickname)"""
        filter_key = list(filter_data.keys())[0]  # Get the first key from the filter_data
        filter_value = filter_data[filter_key]    # Get the corresponding value

        query = f"""
        MATCH (u:{self.label} {{{filter_key}: $filter_value}})
        RETURN u
        """
        with self.driver.session() as session:
            result = session.run(query, filter_value=filter_value)
            record = result.single()  # Get the first (and only) record
            if record:
                return record["u"]  # Return the actual node, not a dictionary
            return None  # Return None if no record found

    def add_list(self, usuario_id, lista):
        self.create_relationship(usuario_id, lista, "HAS_LIST")

class Compra(Neo4jCRUDBase):
    label = "Compra"

    def insert_one(self, data):
        data['id'] = str(uuid4())

        query = f"""
        CREATE (c:{self.label} {{
            id: $id,
            comp_data: $comp_data,
            comp_status: $comp_status,
            comp_dataChegada: $comp_dataChegada,
            comp_valor: $comp_valor,
            comp_notaFiscal: $comp_notaFiscal
        }})
        RETURN c
        """
        with self.driver.session() as session:
            result = session.run(query, **data)
            return result.single()[0]

    def update_one(self, compra_id, updated_data):
        set_clauses = [f"c.{key} = ${key}" for key in updated_data]
        set_clause = ", ".join(set_clauses)

        query = f"""
        MATCH (c:{self.label} {{id: $id}})
        SET {set_clause}
        RETURN c
        """
        params = updated_data.copy()
        params['id'] = compra_id
        with self.driver.session() as session:
            result = session.run(query, **params)
            return result.single()

    def delete_one(self, compra_id):
        query = f"""
        MATCH (c:{self.label} {{id: $id}})
        DETACH DELETE c
        """
        with self.driver.session() as session:
            session.run(query, id=compra_id)

    def find(self):
        query = f"""
        MATCH (c:{self.label})
        RETURN c
        """
        with self.driver.session() as session:
            result = session.run(query)
            return [dict(record["c"]) for record in result]

    def add_product(self, compra_id, produto):
        self.create_relationship(compra_id, produto, "CONTAINS_PRODUCT")

class Produto(Neo4jCRUDBase):
    label = "Produto"

    def insert_one(self, data):
        data['id'] = str(uuid4())

        query = f"""
        CREATE (p:{self.label} {{
            id: $id,
            prod_nome: $prod_nome,
            prod_valorTot: $prod_valorTot,
            prod_estoque: $prod_estoque,
            prod_imagens: $prod_imagens,
            prod_descricao: $prod_descricao,
            prod_categoria: $prod_categoria
        }})
        RETURN p
        """
        with self.driver.session() as session:
            result = session.run(query, **data)
            node = result.single()[0]  # This will get the Node object, not the Record.
            return node  # Return the Node directly, not the Record

    def update_one(self, produto_id, updated_data):
        set_clauses = [f"p.{key} = ${key}" for key in updated_data]
        set_clause = ", ".join(set_clauses)

        query = f"""
        MATCH (p:{self.label} {{id: $id}})
        SET {set_clause}
        RETURN p
        """
        params = updated_data.copy()
        params['id'] = produto_id
        with self.driver.session() as session:
            result = session.run(query, **params)
            return result.single()

    def delete_one(self, produto_id):
        query = f"""
        MATCH (p:{self.label} {{id: $id}})
        DETACH DELETE p
        """
        with self.driver.session() as session:
            session.run(query, id=produto_id)

    def find(self):
        query = f"""
        MATCH (p:{self.label})
        RETURN p
        """
        with self.driver.session() as session:
            result = session.run(query)
            return [dict(record["p"]) for record in result]

    def add_vendedor(self, produto_id, usuario):
        # Check if the usuario is a vendedor
        if usuario['usu_tipo'] == 'vendedor':
            self.create_relationship(produto_id, usuario, "VENDIDO_POR")

    def find_one(self, filter_data):
        """Find one Produto node by filter_data (e.g., by id or prod_nome)"""
        filter_key = list(filter_data.keys())[0]  # Get the first key from the filter_data
        filter_value = filter_data[filter_key]    # Get the corresponding value

        query = f"""
        MATCH (p:{self.label} {{{filter_key}: $filter_value}})
        RETURN p
        """
        with self.driver.session() as session:
            result = session.run(query, filter_value=filter_value)
            record = result.single()  # Get the first (and only) record
            if record:
                return record["p"]  # Return the actual node, not a dictionary
            return None  # Return None if no record found
