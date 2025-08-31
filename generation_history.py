import json
import os
import tempfile
import uuid
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
import base64
import io
from PIL import Image
from logger import logger

class GenerationRecord:
    """Representa um registro de geração individual"""

    def __init__(self, caption: str, model: str, latex_code: str,
                 image_data: Optional[bytes] = None, similarity_metrics: Optional[Dict] = None):
        self.id = str(uuid.uuid4())
        self.timestamp = datetime.now()
        self.caption = caption
        self.model = model
        self.latex_code = latex_code
        self.image_data = image_data  # Base64 encoded image
        self.similarity_metrics = similarity_metrics or {}
        self.tags = []

    def to_dict(self) -> Dict[str, Any]:
        """Converte o registro para dicionário"""
        return {
            'id': self.id,
            'timestamp': self.timestamp.isoformat(),
            'caption': self.caption,
            'model': self.model,
            'latex_code': self.latex_code,
            'image_data': self.image_data,
            'similarity_metrics': self.similarity_metrics,
            'tags': self.tags
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'GenerationRecord':
        """Cria registro a partir de dicionário"""
        record = cls(
            caption=data['caption'],
            model=data['model'],
            latex_code=data['latex_code'],
            image_data=data.get('image_data'),
            similarity_metrics=data.get('similarity_metrics', {})
        )
        record.id = data['id']
        record.timestamp = datetime.fromisoformat(data['timestamp'])
        record.tags = data.get('tags', [])
        return record

    def get_image_as_pil(self) -> Optional[Image.Image]:
        """Retorna a imagem como objeto PIL"""
        if self.image_data:
            try:
                image_bytes = base64.b64decode(self.image_data)
                return Image.open(io.BytesIO(image_bytes))
            except Exception as e:
                logger.error(f"Erro ao decodificar imagem: {e}")
        return None

    def get_summary(self) -> str:
        """Retorna resumo do registro"""
        time_str = self.timestamp.strftime("%H:%M:%S")
        caption_short = self.caption[:50] + "..." if len(self.caption) > 50 else self.caption

        summary = f"🕒 {time_str} | 🤖 {self.model} | 📝 {caption_short}"

        if self.similarity_metrics.get('ssim'):
            ssim = self.similarity_metrics['ssim']
            summary += f" | 📊 SSIM: {ssim:.3f}"

        return summary

class GenerationHistory:
    """Gerencia o histórico de gerações"""

    def __init__(self, storage_dir: str = "history", max_records: int = 50):
        self.storage_dir = storage_dir
        self.max_records = max_records
        self.records: List[GenerationRecord] = []

        # Criar diretório se não existir
        os.makedirs(self.storage_dir, exist_ok=True)

        # Carregar histórico existente
        self._load_history()

    def _get_history_file(self) -> str:
        """Retorna caminho do arquivo de histórico"""
        return os.path.join(self.storage_dir, "generations.json")

    def _load_history(self):
        """Carrega histórico do arquivo"""
        history_file = self._get_history_file()

        if os.path.exists(history_file):
            try:
                with open(history_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)

                self.records = []
                for record_data in data.get('records', []):
                    try:
                        record = GenerationRecord.from_dict(record_data)
                        self.records.append(record)
                    except Exception as e:
                        logger.warning(f"Erro ao carregar registro: {e}")

                logger.info(f"Histórico carregado: {len(self.records)} registros")

            except Exception as e:
                logger.error(f"Erro ao carregar histórico: {e}")
                self.records = []
        else:
            logger.info("Nenhum histórico encontrado, iniciando vazio")

    def _save_history(self):
        """Salva histórico no arquivo"""
        history_file = self._get_history_file()

        try:
            data = {
                'version': '1.0',
                'last_updated': datetime.now().isoformat(),
                'records': [record.to_dict() for record in self.records]
            }

            with open(history_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)

            logger.debug(f"Histórico salvo: {len(self.records)} registros")

        except Exception as e:
            logger.error(f"Erro ao salvar histórico: {e}")

    def add_generation(self, caption: str, model: str, latex_code: str,
                      image_buffer: Optional[io.BytesIO] = None,
                      similarity_metrics: Optional[Dict] = None) -> GenerationRecord:
        """Adiciona nova geração ao histórico"""

        # Codificar imagem se fornecida
        image_data = None
        if image_buffer:
            try:
                image_buffer.seek(0)
                image_bytes = image_buffer.getvalue()
                image_data = base64.b64encode(image_bytes).decode('utf-8')
            except Exception as e:
                logger.warning(f"Erro ao codificar imagem: {e}")

        # Criar registro
        record = GenerationRecord(
            caption=caption,
            model=model,
            latex_code=latex_code,
            image_data=image_data,
            similarity_metrics=similarity_metrics
        )

        # Adicionar ao início da lista
        self.records.insert(0, record)

        # Limitar número de registros
        if len(self.records) > self.max_records:
            self.records = self.records[:self.max_records]

        # Salvar
        self._save_history()

        logger.info(f"Nova geração adicionada ao histórico: {record.id}")
        return record

    def get_recent_generations(self, limit: int = 10) -> List[GenerationRecord]:
        """Retorna gerações mais recentes"""
        return self.records[:limit]

    def get_generation_by_id(self, record_id: str) -> Optional[GenerationRecord]:
        """Retorna geração por ID"""
        for record in self.records:
            if record.id == record_id:
                return record
        return None

    def delete_generation(self, record_id: str) -> bool:
        """Remove geração do histórico"""
        for i, record in enumerate(self.records):
            if record.id == record_id:
                del self.records[i]
                self._save_history()
                logger.info(f"Geração removida: {record_id}")
                return True
        return False

    def clear_history(self):
        """Limpa todo o histórico"""
        self.records = []
        self._save_history()
        logger.info("Histórico limpo")

    def get_stats(self) -> Dict[str, Any]:
        """Retorna estatísticas do histórico"""
        if not self.records:
            return {
                'total_generations': 0,
                'oldest_generation': None,
                'newest_generation': None,
                'models_used': [],
                'avg_caption_length': 0
            }

        oldest = min(r.timestamp for r in self.records)
        newest = max(r.timestamp for r in self.records)
        models = list(set(r.model for r in self.records))
        avg_caption_length = sum(len(r.caption) for r in self.records) / len(self.records)

        return {
            'total_generations': len(self.records),
            'oldest_generation': oldest.isoformat(),
            'newest_generation': newest.isoformat(),
            'models_used': models,
            'avg_caption_length': int(avg_caption_length)
        }

    def export_latex_file(self, record_id: str) -> Optional[str]:
        """Exporta código LaTeX para arquivo temporário"""
        record = self.get_generation_by_id(record_id)
        if not record:
            return None

        try:
            # Criar arquivo temporário
            temp_fd, temp_path = tempfile.mkstemp(suffix='.tex', prefix='latex_generation_')

            with os.fdopen(temp_fd, 'w', encoding='utf-8') as f:
                f.write(record.latex_code)

            logger.info(f"Código LaTeX exportado para: {temp_path}")
            return temp_path

        except Exception as e:
            logger.error(f"Erro ao exportar LaTeX: {e}")
            return None

    def export_image_file(self, record_id: str) -> Optional[str]:
        """Exporta imagem para arquivo temporário"""
        record = self.get_generation_by_id(record_id)
        if not record or not record.image_data:
            return None

        try:
            # Criar arquivo temporário
            temp_fd, temp_path = tempfile.mkstemp(suffix='.png', prefix='latex_image_')

            with os.fdopen(temp_fd, 'wb') as f:
                image_bytes = base64.b64decode(record.image_data)
                f.write(image_bytes)

            logger.info(f"Imagem exportada para: {temp_path}")
            return temp_path

        except Exception as e:
            logger.error(f"Erro ao exportar imagem: {e}")
            return None

# Instância global do histórico
history_manager = GenerationHistory()
