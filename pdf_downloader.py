#!/usr/bin/env python3
"""
Script pour rechercher et télécharger des PDFs gratuits
"""

import requests
from bs4 import BeautifulSoup
import os
from urllib.parse import urljoin, urlparse
import re

class PDFDownloader:
    def __init__(self, download_folder="pdfs_downloaded"):
        """Initialise le téléchargeur de PDFs"""
        self.download_folder = download_folder
        if not os.path.exists(download_folder):
            os.makedirs(download_folder)
        
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
    
    def search_pdfs_on_site(self, url, search_term=None):
        """
        Cherche des PDFs sur un site web
        
        Args:
            url: L'URL du site à explorer
            search_term: Terme de recherche optionnel pour filtrer les PDFs
        
        Returns:
            Liste des URLs de PDFs trouvés
        """
        print(f"\n🔍 Recherche de PDFs sur: {url}")
        if search_term:
            print(f"   Terme de recherche: '{search_term}'")
        
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            pdf_links = []
            
            # Chercher tous les liens
            for link in soup.find_all('a', href=True):
                href = link['href']
                
                # Vérifier si c'est un lien PDF
                if href.lower().endswith('.pdf') or '.pdf' in href.lower():
                    full_url = urljoin(url, href)
                    
                    # Filtrer par terme de recherche si fourni
                    if search_term:
                        link_text = link.get_text().lower()
                        if search_term.lower() in link_text or search_term.lower() in href.lower():
                            pdf_links.append({
                                'url': full_url,
                                'title': link.get_text().strip() or os.path.basename(urlparse(full_url).path)
                            })
                    else:
                        pdf_links.append({
                            'url': full_url,
                            'title': link.get_text().strip() or os.path.basename(urlparse(full_url).path)
                        })
            
            print(f"✅ {len(pdf_links)} PDF(s) trouvé(s)")
            return pdf_links
            
        except Exception as e:
            print(f"❌ Erreur lors de la recherche: {e}")
            return []
    
    def download_pdf(self, pdf_url, filename=None):
        """
        Télécharge un PDF depuis une URL
        
        Args:
            pdf_url: URL du PDF à télécharger
            filename: Nom du fichier (optionnel)
        """
        try:
            print(f"\n⬇️  Téléchargement: {pdf_url}")
            
            response = requests.get(pdf_url, headers=self.headers, timeout=30, stream=True)
            response.raise_for_status()
            
            # Générer un nom de fichier si non fourni
            if not filename:
                filename = os.path.basename(urlparse(pdf_url).path)
                if not filename.endswith('.pdf'):
                    filename += '.pdf'
            
            # Nettoyer le nom de fichier
            filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
            filepath = os.path.join(self.download_folder, filename)
            
            # Télécharger le fichier
            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
            
            print(f"✅ Téléchargé: {filename}")
            return filepath
            
        except Exception as e:
            print(f"❌ Erreur lors du téléchargement: {e}")
            return None
    
    def download_from_direct_url(self, pdf_url):
        """Télécharge directement un PDF depuis son URL"""
        return self.download_pdf(pdf_url)
    
    def search_and_download(self, site_url, search_term=None, max_downloads=5):
        """
        Cherche et télécharge des PDFs depuis un site
        
        Args:
            site_url: URL du site à explorer
            search_term: Terme de recherche (optionnel)
            max_downloads: Nombre maximum de PDFs à télécharger
        """
        pdf_links = self.search_pdfs_on_site(site_url, search_term)
        
        if not pdf_links:
            print("\n❌ Aucun PDF trouvé")
            return []
        
        print(f"\n📋 PDFs trouvés:")
        for i, pdf in enumerate(pdf_links[:max_downloads], 1):
            print(f"   {i}. {pdf['title']}")
        
        downloaded = []
        for i, pdf in enumerate(pdf_links[:max_downloads], 1):
            result = self.download_pdf(pdf['url'], f"{i}_{pdf['title']}.pdf")
            if result:
                downloaded.append(result)
        
        print(f"\n✨ Terminé! {len(downloaded)} PDF(s) téléchargé(s) dans '{self.download_folder}'")
        return downloaded


def main():
    """Fonction principale avec menu interactif"""
    print("=" * 60)
    print("📚 TÉLÉCHARGEUR DE PDFs GRATUITS")
    print("=" * 60)
    
    downloader = PDFDownloader()
    
    while True:
        print("\n" + "=" * 60)
        print("MENU:")
        print("1. Rechercher et télécharger des PDFs sur un site")
        print("2. Télécharger un PDF depuis une URL directe")
        print("3. Quitter")
        print("=" * 60)
        
        choice = input("\nChoix (1-3): ").strip()
        
        if choice == '1':
            site_url = input("\n🌐 Entrez l'URL du site: ").strip()
            search_term = input("🔍 Entrez un terme de recherche (ou appuyez sur Entrée pour tous): ").strip()
            max_dl = input("📊 Nombre max de PDFs à télécharger (défaut: 5): ").strip()
            
            try:
                max_downloads = int(max_dl) if max_dl else 5
            except:
                max_downloads = 5
            
            if search_term:
                downloader.search_and_download(site_url, search_term, max_downloads)
            else:
                downloader.search_and_download(site_url, None, max_downloads)
        
        elif choice == '2':
            pdf_url = input("\n🔗 Entrez l'URL du PDF: ").strip()
            downloader.download_from_direct_url(pdf_url)
        
        elif choice == '3':
            print("\n👋 Au revoir!")
            break
        
        else:
            print("\n❌ Choix invalide")


if __name__ == "__main__":
    main()