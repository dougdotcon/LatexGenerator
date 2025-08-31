import os
import tempfile
import zipfile
import json
from datetime import datetime
from typing import List, Optional, Tuple
from logger import logger

class DownloadManager:
    """Gerencia downloads de arquivos gerados"""

    def __init__(self, temp_dir: str = None):
        self.temp_dir = temp_dir or tempfile.gettempdir()

    def create_latex_download(self, latex_code: str, filename_prefix: str = "latex_figure") -> str:
        """Cria arquivo LaTeX para download"""

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{filename_prefix}_{timestamp}.tex"

        try:
            filepath = os.path.join(self.temp_dir, filename)

            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(latex_code)

            logger.info(f"Arquivo LaTeX criado para download: {filepath}")
            return filepath

        except Exception as e:
            logger.error(f"Erro ao criar arquivo LaTeX: {e}")
            return None

    def create_image_download(self, image_buffer, filename_prefix: str = "latex_figure") -> str:
        """Cria arquivo de imagem para download"""

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{filename_prefix}_{timestamp}.png"

        try:
            filepath = os.path.join(self.temp_dir, filename)

            with open(filepath, 'wb') as f:
                if hasattr(image_buffer, 'seek'):
                    image_buffer.seek(0)
                    f.write(image_buffer.getvalue())
                else:
                    f.write(image_buffer)

            logger.info(f"Arquivo de imagem criado para download: {filepath}")
            return filepath

        except Exception as e:
            logger.error(f"Erro ao criar arquivo de imagem: {e}")
            return None

    def create_batch_download(self, files: List[Tuple[str, str]],
                            filename_prefix: str = "latex_batch") -> str:
        """Cria arquivo ZIP com múltiplos arquivos"""

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        zip_filename = f"{filename_prefix}_{timestamp}.zip"

        try:
            zip_filepath = os.path.join(self.temp_dir, zip_filename)

            with zipfile.ZipFile(zip_filepath, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for file_path, arcname in files:
                    if os.path.exists(file_path):
                        zipf.write(file_path, arcname)
                        logger.debug(f"Arquivo adicionado ao ZIP: {arcname}")

            logger.info(f"Arquivo ZIP criado: {zip_filepath}")
            return zip_filepath

        except Exception as e:
            logger.error(f"Erro ao criar arquivo ZIP: {e}")
            return None

    def create_project_bundle(self, latex_code: str, image_buffer=None,
                            metadata: dict = None,
                            filename_prefix: str = "latex_project") -> str:
        """Cria bundle completo do projeto (LaTeX + imagem + metadados)"""

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        zip_filename = f"{filename_prefix}_{timestamp}.zip"

        try:
            zip_filepath = os.path.join(self.temp_dir, zip_filename)

            with zipfile.ZipFile(zip_filepath, 'w', zipfile.ZIP_DEFLATED) as zipf:

                # Adicionar código LaTeX
                latex_filename = f"{filename_prefix}.tex"
                zipf.writestr(latex_filename, latex_code)

                # Adicionar imagem se disponível
                if image_buffer:
                    image_filename = f"{filename_prefix}.png"
                    if hasattr(image_buffer, 'seek'):
                        image_buffer.seek(0)
                        zipf.writestr(image_filename, image_buffer.getvalue())
                    else:
                        zipf.writestr(image_filename, image_buffer)

                # Adicionar metadados JSON
                if metadata:
                    metadata_filename = f"{filename_prefix}_metadata.json"
                    metadata_json = json.dumps(metadata, indent=2, ensure_ascii=False)
                    zipf.writestr(metadata_filename, metadata_json)

                # Adicionar README
                readme_content = self._generate_readme(metadata or {})
                zipf.writestr("README.txt", readme_content)

            logger.info(f"Bundle do projeto criado: {zip_filepath}")
            return zip_filepath

        except Exception as e:
            logger.error(f"Erro ao criar bundle do projeto: {e}")
            return None

    def _generate_readme(self, metadata: dict) -> str:
        """Gera conteúdo README para o bundle"""

        readme = """LATEX FIGURE GENERATOR - PROJECT BUNDLE
=====================================

Este arquivo contém uma figura LaTeX gerada automaticamente.

Conteúdo do bundle:
- .tex: Código LaTeX compilável
- .png: Imagem renderizada (se disponível)
- _metadata.json: Informações sobre a geração
- README.txt: Este arquivo

Instruções de uso:
1. Abra o arquivo .tex em qualquer editor LaTeX
2. Compile com pdflatex, xelatex ou tectonic
3. A imagem .png é uma pré-visualização renderizada

"""

        if metadata:
            readme += "\nMetadados da geração:\n"
            for key, value in metadata.items():
                readme += f"- {key}: {value}\n"

        readme += "\nGerado em: " + datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        readme += "\nPelo Gerador de Figuras LaTeX"

        return readme

    def cleanup_temp_files(self, file_paths: List[str]):
        """Remove arquivos temporários"""

        for file_path in file_paths:
            try:
                if os.path.exists(file_path):
                    os.remove(file_path)
                    logger.debug(f"Arquivo temporário removido: {file_path}")
            except Exception as e:
                logger.warning(f"Erro ao remover arquivo temporário {file_path}: {e}")

    def get_file_size(self, filepath: str) -> str:
        """Retorna tamanho do arquivo em formato legível"""

        if not os.path.exists(filepath):
            return "Arquivo não encontrado"

        size_bytes = os.path.getsize(filepath)

        # Converter para unidades legíveis
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024.0

        return f"{size_bytes:.1f} TB"

# Instância global do gerenciador de downloads
download_manager = DownloadManager()
