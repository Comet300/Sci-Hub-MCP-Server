import re
import urllib3
import requests
from urllib.parse import urljoin

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

HTTP_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
}

WORKING_SCIHUB_MIRRORS = [
    "sci-hub.box",
    "sci-hub.se",
    "sci-hub.st",
    "sci-hub.ru",
    "sci-hub.ee",
    "sci-hub.wf",
    "www.sci-hub.in",
]

def _fetch_from_scihub_direct(identifier):
    """
    Bypass the `scihub` package's broken scraper. Hits each working mirror,
    parses the modern Sci-Hub layout (citation_pdf_url meta tag + page title).
    Returns a dict or None.
    """
    for mirror in WORKING_SCIHUB_MIRRORS:
        url = f"https://{mirror}/{identifier}"
        try:
            r = requests.get(url, headers=HTTP_HEADERS, verify=False, timeout=30, allow_redirects=True)
        except requests.RequestException:
            continue
        if r.status_code != 200 or not r.text:
            continue

        m = re.search(r'<meta\s+name="citation_pdf_url"\s+content="([^"]+)"', r.text)
        if not m:
            # fallback: <object data="...pdf...">
            m = re.search(r'<object[^>]+data\s*=\s*"([^"]+\.pdf[^"]*)"', r.text)
        if not m:
            continue

        pdf_url = m.group(1)
        if pdf_url.startswith("//"):
            pdf_url = "https:" + pdf_url
        elif pdf_url.startswith("/"):
            pdf_url = urljoin(f"https://{mirror}", pdf_url)
        # strip pdf viewer anchors like #navpanes=0&view=FitH
        pdf_url = pdf_url.split("#", 1)[0]

        title_m = re.search(r"<title>\s*Sci-Hub\.?\s*([^<]+?)\s*</title>", r.text)
        title = title_m.group(1).strip() if title_m else ""

        return {"pdf_url": pdf_url, "title": title, "mirror": mirror}
    return None

def search_paper_by_doi(doi):
    """通过 DOI 在 Sci-Hub 上搜索论文"""
    direct = _fetch_from_scihub_direct(doi)
    if direct:
        meta = _crossref_metadata(doi)
        return {
            'doi': doi,
            'pdf_url': direct['pdf_url'],
            'status': 'success',
            'title': meta.get('title') or direct.get('title', ''),
            'author': meta.get('author', ''),
            'year': meta.get('year', ''),
        }
    return {'doi': doi, 'status': 'not_found'}

def _crossref_metadata(doi):
    try:
        r = requests.get(f"https://api.crossref.org/works/{doi}", timeout=15)
        if r.status_code != 200:
            return {}
        msg = r.json().get("message", {})
        title = (msg.get("title") or [""])[0]
        authors = ", ".join(
            f"{a.get('given', '')} {a.get('family', '')}".strip()
            for a in msg.get("author", [])
        )
        year = ""
        for key in ("published-print", "published-online", "issued", "created"):
            parts = msg.get(key, {}).get("date-parts")
            if parts and parts[0]:
                year = str(parts[0][0])
                break
        return {"title": title, "author": authors, "year": year}
    except Exception:
        return {}

def search_paper_by_title(title):
    """通过标题在 Sci-Hub 上搜索论文"""
    # 由于 SciHub 包不支持 search 方法，我们改用 DOI 搜索
    # 首先尝试从 CrossRef 获取 DOI
    try:
        url = f"https://api.crossref.org/works?query.title={title}&rows=1"
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json()
            if data['message']['items']:
                doi = data['message']['items'][0]['DOI']
                return search_paper_by_doi(doi)
    except Exception as e:
        print(f"CrossRef 搜索出错: {str(e)}")
    
    return {
        'title': title,
        'status': 'not_found'
    }

def search_papers_by_keyword(keyword, num_results=10):
    """通过关键词搜索论文，返回元数据列表"""
    # 使用 CrossRef API 进行搜索
    papers = []
    try:
        url = f"https://api.crossref.org/works?query={keyword}&rows={num_results}"
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json()
            for item in data['message']['items']:
                doi = item.get('DOI')
                if doi:
                    result = search_paper_by_doi(doi)
                    if result['status'] == 'success':
                        papers.append(result)
    except Exception as e:
        print(f"搜索出错: {str(e)}")
    
    return papers

def download_paper(pdf_url, output_path):
    """下载论文 PDF"""
    try:
        r = requests.get(pdf_url, headers=HTTP_HEADERS, verify=False, timeout=60, stream=True)
        if r.status_code != 200:
            print(f"下载出错: HTTP {r.status_code}")
            return False
        with open(output_path, "wb") as f:
            for chunk in r.iter_content(chunk_size=65536):
                if chunk:
                    f.write(chunk)
        return True
    except Exception as e:
        print(f"下载出错: {str(e)}")
        return False


if __name__ == "__main__":
    print("Sci-Hub 论文搜索测试\n")

    # 1. DOI 搜索测试
    print("1. 通过 DOI 搜索论文")
    test_doi = "10.1002/jcad.12075"  # 一篇神经科学相关的论文
    result = search_paper_by_doi(test_doi)
    
    if result['status'] == 'success':
        print(f"标题: {result['title']}")
        print(f"作者: {result['author']}")
        print(f"年份: {result['year']}")
        print(f"PDF URL: {result['pdf_url']}")
        
        # 尝试下载论文
        output_file = f"paper_{test_doi.replace('/', '_')}.pdf"
        if download_paper(result['pdf_url'], output_file):
            print(f"论文已下载到: {output_file}")
        else:
            print("论文下载失败")
    else:
        print(f"未找到 DOI 为 {test_doi} 的论文")

    # 2. 标题搜索测试
    print("\n2. 通过标题搜索论文")
    test_title = "Choosing Assessment Instruments for Posttraumatic Stress Disorder Screening and Outcome Research"
    result = search_paper_by_title(test_title)
    
    if result['status'] == 'success':
        print(f"DOI: {result['doi']}")
        print(f"作者: {result['author']}")
        print(f"年份: {result['year']}")
        print(f"PDF URL: {result['pdf_url']}")
    else:
        print(f"未找到标题为 '{test_title}' 的论文")

    # 3. 关键词搜索测试
    print("\n3. 通过关键词搜索论文")
    test_keyword = "artificial intelligence medicine 2023"
    papers = search_papers_by_keyword(test_keyword, num_results=3)
    
    for i, paper in enumerate(papers, 1):
        print(f"\n论文 {i}:")
        print(f"标题: {paper['title']}")
        print(f"DOI: {paper['doi']}")
        print(f"作者: {paper['author']}")
        print(f"年份: {paper['year']}")
        if paper.get('pdf_url'):
            print(f"PDF URL: {paper['pdf_url']}")

