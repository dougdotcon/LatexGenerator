import numpy as np
from skimage.metrics import structural_similarity as ssim
from skimage.metrics import mean_squared_error as mse
from skimage.metrics import peak_signal_noise_ratio as psnr
import imagehash
from PIL import Image
import io
from logger import logger

class ImageEvaluator:
    """Classe para avaliar similaridade entre imagens usando métricas visuais"""

    def __init__(self):
        self.metrics = {}

    def pil_to_numpy(self, pil_image):
        """
        Converte imagem PIL para array numpy

        Args:
            pil_image: Imagem PIL

        Returns:
            np.ndarray: Array numpy RGB
        """
        return np.array(pil_image.convert('RGB'))

    def calculate_ssim(self, image1, image2):
        """
        Calcula SSIM (Structural Similarity Index) entre duas imagens

        Args:
            image1: Primeira imagem (PIL ou numpy array)
            image2: Segunda imagem (PIL ou numpy array)

        Returns:
            float: Valor SSIM (0-1, onde 1 é idêntico)
        """
        try:
            if isinstance(image1, Image.Image):
                img1 = self.pil_to_numpy(image1)
            else:
                img1 = image1

            if isinstance(image2, Image.Image):
                img2 = self.pil_to_numpy(image2)
            else:
                img2 = image2

            # Redimensionar imagens para o mesmo tamanho se necessário
            if img1.shape != img2.shape:
                # Usar a menor dimensão como referência
                min_height = min(img1.shape[0], img2.shape[0])
                min_width = min(img1.shape[1], img2.shape[1])

                img1 = img1[:min_height, :min_width]
                img2 = img2[:min_height, :min_width]

            # Calcular SSIM para cada canal de cor
            ssim_values = []
            for channel in range(3):  # RGB
                channel_ssim = ssim(
                    img1[:, :, channel],
                    img2[:, :, channel],
                    data_range=255,
                    win_size=11
                )
                ssim_values.append(channel_ssim)

            avg_ssim = np.mean(ssim_values)
            logger.info(f"SSIM calculado: {avg_ssim:.4f}")
            return avg_ssim

        except Exception as e:
            logger.error(f"Erro no cálculo SSIM: {str(e)}")
            return None

    def calculate_mse(self, image1, image2):
        """
        Calcula MSE (Mean Squared Error) entre duas imagens

        Args:
            image1: Primeira imagem
            image2: Segunda imagem

        Returns:
            float: Valor MSE (menor = mais similar)
        """
        try:
            if isinstance(image1, Image.Image):
                img1 = self.pil_to_numpy(image1)
            else:
                img1 = image1

            if isinstance(image2, Image.Image):
                img2 = self.pil_to_numpy(image2)
            else:
                img2 = image2

            # Redimensionar se necessário
            if img1.shape != img2.shape:
                min_height = min(img1.shape[0], img2.shape[0])
                min_width = min(img1.shape[1], img2.shape[1])

                img1 = img1[:min_height, :min_width]
                img2 = img2[:min_height, :min_width]

            mse_value = mse(img1.astype(float), img2.astype(float))
            logger.info(f"MSE calculado: {mse_value:.4f}")
            return mse_value

        except Exception as e:
            logger.error(f"Erro no cálculo MSE: {str(e)}")
            return None

    def calculate_psnr(self, image1, image2):
        """
        Calcula PSNR (Peak Signal-to-Noise Ratio) entre duas imagens

        Args:
            image1: Primeira imagem
            image2: Segunda imagem

        Returns:
            float: Valor PSNR (maior = mais similar)
        """
        try:
            if isinstance(image1, Image.Image):
                img1 = self.pil_to_numpy(image1)
            else:
                img1 = image1

            if isinstance(image2, Image.Image):
                img2 = self.pil_to_numpy(image2)
            else:
                img2 = image2

            # Redimensionar se necessário
            if img1.shape != img2.shape:
                min_height = min(img1.shape[0], img2.shape[0])
                min_width = min(img1.shape[1], img2.shape[1])

                img1 = img1[:min_height, :min_width]
                img2 = img2[:min_height, :min_width]

            psnr_value = psnr(img1, img2, data_range=255)
            logger.info(f"PSNR calculado: {psnr_value:.4f}")
            return psnr_value

        except Exception as e:
            logger.error(f"Erro no cálculo PSNR: {str(e)}")
            return None

    def calculate_perceptual_hash(self, image, hash_size=8):
        """
        Calcula perceptual hash (pHash) da imagem

        Args:
            image: Imagem PIL
            hash_size: Tamanho do hash

        Returns:
            str: Hash perceptual como string
        """
        try:
            if isinstance(image, Image.Image):
                phash = imagehash.phash(image, hash_size=hash_size)
                hash_str = str(phash)
                logger.info(f"pHash calculado: {hash_str}")
                return hash_str
            else:
                logger.error("Imagem deve ser PIL Image para pHash")
                return None
        except Exception as e:
            logger.error(f"Erro no cálculo pHash: {str(e)}")
            return None

    def compare_hashes(self, hash1, hash2):
        """
        Compara dois hashes perceptuais

        Args:
            hash1: Primeiro hash
            hash2: Segundo hash

        Returns:
            int: Distância Hamming entre os hashes
        """
        try:
            if isinstance(hash1, str):
                hash1 = imagehash.hex_to_hash(hash1)
            if isinstance(hash2, str):
                hash2 = imagehash.hex_to_hash(hash2)

            distance = hash1 - hash2
            logger.info(f"Distância Hamming: {distance}")
            return distance
        except Exception as e:
            logger.error(f"Erro na comparação de hashes: {str(e)}")
            return None

    def evaluate_similarity(self, generated_image, target_image):
        """
        Avalia similaridade entre imagem gerada e imagem alvo usando múltiplas métricas

        Args:
            generated_image: Imagem gerada (PIL ou buffer)
            target_image: Imagem alvo (PIL ou buffer)

        Returns:
            dict: Dicionário com todas as métricas calculadas
        """
        logger.info("Iniciando avaliação de similaridade visual")

        # Converter buffers para PIL se necessário
        if hasattr(generated_image, 'seek'):
            generated_image.seek(0)
            generated_pil = Image.open(generated_image)
        else:
            generated_pil = generated_image

        if hasattr(target_image, 'seek'):
            target_image.seek(0)
            target_pil = Image.open(target_image)
        else:
            target_pil = target_image

        results = {
            'ssim': None,
            'mse': None,
            'psnr': None,
            'hash_distance': None,
            'generated_hash': None,
            'target_hash': None
        }

        try:
            # Calcular métricas
            results['ssim'] = self.calculate_ssim(generated_pil, target_pil)
            results['mse'] = self.calculate_mse(generated_pil, target_pil)
            results['psnr'] = self.calculate_psnr(generated_pil, target_pil)

            # Calcular hashes perceptuais
            results['generated_hash'] = self.calculate_perceptual_hash(generated_pil)
            results['target_hash'] = self.calculate_perceptual_hash(target_pil)

            if results['generated_hash'] and results['target_hash']:
                results['hash_distance'] = self.compare_hashes(
                    results['generated_hash'],
                    results['target_hash']
                )

            logger.info(f"Avaliação concluída: {results}")
            return results

        except Exception as e:
            logger.error(f"Erro na avaliação de similaridade: {str(e)}")
            return results

    def get_similarity_report(self, metrics):
        """
        Gera relatório textual das métricas de similaridade

        Args:
            metrics: Dicionário com métricas

        Returns:
            str: Relatório formatado
        """
        report = "📊 **Relatório de Similaridade Visual**\n\n"

        if metrics.get('ssim') is not None:
            ssim_value = metrics['ssim']
            if ssim_value >= 0.9:
                quality = "🟢 Excelente"
            elif ssim_value >= 0.7:
                quality = "🟡 Boa"
            elif ssim_value >= 0.5:
                quality = "🟠 Regular"
            else:
                quality = "🔴 Baixa"

            report += f"**SSIM**: {ssim_value:.4f} - {quality}\n"

        if metrics.get('mse') is not None:
            mse_value = metrics['mse']
            report += f"**MSE**: {mse_value:.2f} (menor = melhor)\n"

        if metrics.get('psnr') is not None:
            psnr_value = metrics['psnr']
            report += f"**PSNR**: {psnr_value:.2f} dB (maior = melhor)\n"

        if metrics.get('hash_distance') is not None:
            hash_dist = metrics['hash_distance']
            if hash_dist <= 5:
                hash_quality = "🟢 Muito similar"
            elif hash_dist <= 15:
                hash_quality = "🟡 Similar"
            elif hash_dist <= 25:
                hash_quality = "🟠 Pouco similar"
            else:
                hash_quality = "🔴 Muito diferente"

            report += f"**Distância pHash**: {hash_dist} - {hash_quality}\n"

        if all(v is None for v in metrics.values() if isinstance(v, (int, float))):
            report += "❌ Não foi possível calcular métricas de similaridade.\n"

        return report
