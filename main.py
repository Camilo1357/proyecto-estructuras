import json
from typing import Any, Optional, List, Dict

class NodeTree:
    def __init__(self,key, value: Any):
        self.key = key
        self.value = value
        self.children = LinkedListChild()

    def __repr__(self):
        return f"{self.key}: {self.value}"

class NodeList:
    def __init__(self, value: NodeTree, next = None):
        self.value: NodeTree = value
        self.next = next

    def __repr__(self) -> str:
        return f"{self.value} -> {self.next}"

class GeneralTree:
    def __init__(self):
        self.root: Optional[NodeTree] = None

    def insert(self, parent: Optional[Any], value: Any) -> None:
        new_node = NodeTree(value)

        if self.root is None:
            if parent is None:
                self.root = new_node
            else:
                print(f"Árbol vacío. No existe el padre '{parent}'.")
            return

        parent_node = self._find(self.root, parent)
        if parent_node:
            parent_node.children.append(new_node)
        else:
            print(f"No se encontró el nodo padre con valor '{parent}'.")
        
    def __repr__(self) -> str:
        return self._print_tree(self.root)

    def _print_tree(self, node, level=0):
        if node is None:
            return ""
        texto = "  " * level
        if node.value is None:
            texto += f"{node.key}\n"
        else:
            texto += f"{node.key} → {node.value}\n"
        current = node.children.head
        while current:
            texto += self._print_tree(current.value, level + 1)
            current = current.next
        return texto

class LinkedListChild:
    def __init__(self, head = None):
        self.head = head
        self.size: int = 0

    def append(self, value: NodeTree) -> None:
        if(self.head is None):
            self.head = NodeList(value)
        else:
            current_node = self.head
            while(current_node.next is not None):
                current_node = current_node.next
            current_node.next = NodeList(value)
        self.size += 1

    def __repr__(self) -> str:
        result = ""
        current = self.head
        while current:
            result += str(current.value) + " -> "
            current = current.next
        return result + "None"


class NodeDocs:
    def __init__(self, value: GeneralTree, next: Optional["NodeDocs"] = None):
        self.value = value
        self.next = next

    def __repr__(self) -> str:
        return f"{self.value} -> {self.next}"

class LinkedListDocs:
    def __init__(self, head: Optional["NodeDocs"] = None):
        self.head = head
        self.size: int = 0
    
    def append(self, value: GeneralTree) -> None:
        if(self.head is None):
            self.head = NodeDocs(value) 
        else:
            current_node = self.head
            while(current_node.next is not None):
                current_node = current_node.next
            current_node.next = NodeDocs(value)
        self.size += 1
    
    def __len__(self):
        return self.size

    def __repr__(self) -> str:
        result = ""
        current = self.head
        i = 1
        while current is not None:
            result += f"doc_{i} → "
            current = current.next
            i += 1
        return result + "None"

class json_to_tree:
    def __init__(self,
                 listDocs: LinkedListDocs = LinkedListDocs()):
        self.jsonFile: List[dict]
        self.listDocs: LinkedListDocs = listDocs

    def read_json(self, ruta: str):
        with open(ruta, "r", encoding="utf-8") as archivo:
            data = json.load(archivo)
        return data

    def Jtree(self, jsonFile: List[dict]) -> LinkedListDocs:
        if jsonFile is None:
            return f"Json file is empty"
        
        for doc in jsonFile:
            newTree = GeneralTree()
            newTree.root = NodeTree("root", None)
            self._build_tree(newTree.root, doc)
            self.listDocs.append(newTree)
        
        return self.listDocs
    
    def _build_tree(self, parent: Optional[NodeTree], data: Any) -> None:
        for key, value in data.items():
            new_node = NodeTree(key, None)
            parent.children.append(new_node)
            if isinstance(value, dict):
                self._build_tree(new_node, value)
            else:
                new_node.value = value
            
    def __repr__(self) -> str:
        empty = "empty" if self.listDocs.head is None else "not_empty"
        return f"json_to_tree(docs={self.cont}, listDocs={empty})"
    
class Tree_to_json:
    def __init__(self, listDocs: LinkedListDocs):
        self.listDocs: LinkedListDocs = listDocs
    
    def Tjson(self, listDocs: LinkedListDocs) -> List[dict]:
        json_list = []
        current_doc = listDocs.head

        while current_doc is not None:
            json_list.append(self._build_json(current_doc.value.root))
            current_doc = current_doc.next

        return json_list
    
    def _build_json(self, node: NodeTree) -> dict:
        result = {}

        current = node.children.head
        while current:
            child = current.value
            if child.children.head is None:
                result[child.key] = child.value
            else:
                result[child.key] = self._build_json(child)
            current = current.next
        return result
        
    def __repr__(self) -> str:
        empty = "empty" if self.listDocs.head is None else "not_empty"
        return f"Tree_to_json(listDocs={empty})"
    
class collection:
    def __init__(self, listDocs: LinkedListChild):
        self.listDocs = listDocs

    def find(self, obj_find: Dict[str, Any]) -> List[str]:
     
        results = []
        if self.listDocs.head is None:
            return ["La colección está vacía."]

        current_doc = self.listDocs.head
        doc_index = 1  

        while current_doc is not None:
            tree_root = current_doc.value.root
            
            match = True
            for key, val in obj_find.items():
                path_list = key.split(".")
                
                target_node = self._get_node_by_path(tree_root, path_list)
                
                if target_node is None or not self._eval_condition(target_node.value, val):
                    match = False
                    break
            
            if match:
                results.append(f"se encontro en el doc_{doc_index}")
                
            current_doc = current_doc.next
            doc_index += 1

        if not results:
            return ["No se encontraron documentos que cumplan la consulta."]

        return results

    def _get_node_by_path(self, current_node: NodeTree, path_list: List[str]) -> Optional[NodeTree]:
        
        if not path_list:
            return current_node

        next_key = path_list[0]
        
        
        child_item = current_node.children.head
        while child_item is not None:
            child_node = child_item.value
            if child_node.key == next_key:
                return self._get_node_by_path(child_node, path_list[1:])
            child_item = child_item.next
            
        return None

    def _eval_condition(self, value_in_tree: Any, condition: Any) -> bool:
        
        if not isinstance(condition, dict):
            return value_in_tree == condition

        for op, target_val in condition.items():
            try:
                if op == "$eq" and not (value_in_tree == target_val): return False
                elif op == "$ne" and not (value_in_tree != target_val): return False
                elif op == "$gt" and not (value_in_tree > target_val): return False
                elif op == "$gte" and not (value_in_tree >= target_val): return False
                elif op == "$lt" and not (value_in_tree < target_val): return False
                elif op == "$lte" and not (value_in_tree <= target_val): return False
            except TypeError:
                return False
                
        return True

    def remove_child(self, key_to_remove: str) -> bool:
        
        if self.head is None:
            return False
            
        
        if self.head.value.key == key_to_remove:
            self.head = self.head.next
            self.size -= 1
            return True
            
        
        current = self.head
        while current.next is not None:
            if current.next.value.key == key_to_remove:
                current.next = current.next.next  
                self.size -= 1
                return True
            current = current.next
        return False
    
    def get_max_value(self, path: str) -> Optional[Any]:
        
        
        
        
        max_val = None
        current_doc = self.listDocs.head
        path_list = path.split(".")
        
        while current_doc is not None:
            target_node = self._get_node_by_path(current_doc.value.root, path_list)
            if target_node is not None and target_node.value is not None:
                # Si es el primero que encontramos o es mayor que el máximo actual
                if max_val is None or target_node.value > max_val:
                    max_val = target_node.value
            current_doc = current_doc.next
            
        return max_val
    def delete_document(self, doc_name: str) -> bool:

        if self.listDocs.head is None:
            return False
            
        try:
            target_idx = int(doc_name.split("_")[1])
        except (IndexError, ValueError):
            return False

        
        if target_idx == 1:
            self.listDocs.head = self.listDocs.head.next
            self.listDocs.size -= 1
            return True
            
        
        current = self.listDocs.head
        idx = 1
        while current.next is not None:
            if idx + 1 == target_idx:
                current.next = current.next.next 
                self.listDocs.size -= 1
                return True
            current = current.next
            idx += 1
            
        return False
    
    def get_document_depth(self, doc_name: str) -> int:
        
        try:
            target_idx = int(doc_name.split("_")[1])
        except (IndexError, ValueError):
            return -1

        current_doc = self.listDocs.head
        idx = 1
        while current_doc is not None and idx < target_idx:
            current_doc = current_doc.next
            idx += 1
            
        if current_doc is None:
            return -1
            
        
        return self._calculate_depth(current_doc.value.root)

    def _calculate_depth(self, node: Optional[NodeTree]) -> int:
        if node is None or node.children.head is None:
            return 0
            
        max_child_depth = 0
        child_item = node.children.head
        
        
        while child_item is not None:
            child_depth = self._calculate_depth(child_item.value)
            if child_depth > max_child_depth:
                max_child_depth = child_depth
            child_item = child_item.next
            
        return 1 + max_child_depth
    
    def insert_field_in_doc(self, doc_name: str, parent_path: str, new_key: str, new_value: Any) -> bool:
        try:
            target_idx = int(doc_name.split("_")[1])
        except (IndexError, ValueError):
            return False

        current_doc = self.listDocs.head
        idx = 1
        while current_doc is not None and idx < target_idx:
            current_doc = current_doc.next
            idx += 1
            
        if current_doc is None:
            return False
            
        
        tree_root = current_doc.value.root
        parent_node = self._get_node_by_path(tree_root, parent_path.split("."))
        
        if parent_node is None:
            return False 
            
        new_node = NodeTree(new_key, new_value)
        parent_node.children.append(new_node)
        return True
    
    def all_documents_match(self, query: Dict[str, Any]) -> bool:

        if self.listDocs.head is None:
            return False 

        current_doc = self.listDocs.head

        while current_doc is not None:
            tree_root = current_doc.value.root
            
            
            for path, condition in query.items():
                target_node = self._get_node_by_path(tree_root, path.split("."))
                
                
                if target_node is None or not self._eval_condition(target_node.value, condition):
                    return False 
                    
            current_doc = current_doc.next
            
        return True 
    
    def clone_document(self, doc_name: str) -> bool:
      
        try:
            target_idx = int(doc_name.split("_")[1])
        except (IndexError, ValueError):
            return False

        current_doc = self.listDocs.head
        idx = 1
        while current_doc is not None and idx < target_idx:
            current_doc = current_doc.next
            idx += 1
            
        if current_doc is None:
            return False
            
        
        original_root = current_doc.value.root
        cloned_root = self._copy_tree_node(original_root)
        
        
        new_tree = GeneralTree()
        new_tree.root = cloned_root
        
        
        self.listDocs.append(new_tree)
        return True

    def _copy_tree_node(self, source_node: NodeTree) -> NodeTree:
        
        if source_node is None:
            return None
            
        
        new_node = NodeTree(source_node.key, source_node.value)
        
        
        child_item = source_node.children.head
        while child_item is not None:
            cloned_child = self._copy_tree_node(child_item.value)
            new_node.children.append(cloned_child)
            child_item = child_item.next
            
        return new_node
    
    def find_and_sort(self, query: Dict[str, Any], sort_path: str) -> List[str]: 
        matched_docs = self.find(query) 
        if len(matched_docs) <= 1:
            return matched_docs

        n = len(matched_docs)
        for i in range(n):
            for j in range(0, n - i - 1):
                
                idx_a = int(matched_docs[j].split("_")[1])
                idx_b = int(matched_docs[j+1].split("_")[1])
                
                
                val_a = self._get_value_by_doc_index(idx_a, sort_path)
                
                val_b = self._get_value_by_doc_index(idx_b, sort_path)
                
                
                if val_a > val_b:
                    matched_docs[j], matched_docs[j+1] = matched_docs[j+1], matched_docs[j]
                    
        return matched_docs

    def _get_value_by_doc_index(self, doc_index: int, path: str) -> Any:
        
        current = self.listDocs.head
        idx = 1
        while current is not None and idx < doc_index:
            current = current.next
            idx += 1
        if current is not None:
            node = self._get_node_by_path(current.value.root, path.split("."))
            if node is not None:
                return node.value
        return 0
        
                
"""
example = json_to_tree()
data = example.read_json("/users/camiloacostaotero/Desktop/ejemplo.json")
print(example.Jtree(data))
print(example.Jtree(data).head.value.root.children.head.next.next.next.next.value)
coleccion = collection(example.Jtree(data))
print(coleccion.find2({"direccion.codigo_postal": 110231}))
"""
example = json_to_tree()
data = example.read_json("/users/camiloacostaotero/Desktop/ejemplo.json")

# 1. Llamamos a Jtree UNA SOLA VEZ y guardamos la lista resultante
lista_documentos = example.Jtree(data)

# 2. Si quieres imprimir la lista completa para verificar:
print(lista_documentos)

# 3. Si quieres hacer la prueba de los hijos (como tenías en tu línea 4) de forma limpia:
print(lista_documentos.head.value.root.children.head.next.next.next.next.value)

# 4. Le pasamos esa variable a la colección (ya no llamamos a Jtree otra vez)
coleccion = collection(lista_documentos)

# 5. Ejecutamos el find
print(coleccion.find2({"edad": {"$lt": 32}}))


        



