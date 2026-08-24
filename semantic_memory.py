import git

class SemanticMemory:
    def __init__(self, repo_path: str):
        self.repo_path = repo_path

    def rescue_column_expression(self, relative_file_path: str, target_alias: str) -> str | None:
        """
        Inspecciona los commits previos del archivo para rescatar una métrica
        que haya sido eliminada en la versión actual.
        """
        try:
            repo = git.Repo(self.repo_path)
            commits = list(repo.iter_commits(paths=relative_file_path, max_count=10))
            
            if len(commits) < 2:
                print(f"[SemanticMemory] Repositorio sin histórico suficiente en {relative_file_path}.")
                return None

            for commit in commits[1:]:
                blob = commit.tree / relative_file_path
                content = blob.data_stream.read().decode("utf-8")
                
                for line in content.splitlines():
                    if f"AS {target_alias}".lower() in line.lower():
                        print(f"[SemanticMemory] Expresión '{target_alias}' rescatada del commit {commit.hexsha[:7]}")
                        return line.strip().rstrip(",")
                        
        except Exception as e:
            print(f"[SemanticMemory] Error inspeccionando repositorio: {e}")
            return None
        
        return None