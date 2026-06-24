import os
import requests

urls = [
    "https://lf26-drive.feishucdn.com/object/1000/box-file/591cded32dd342e494e680c808fc14c8T7v2OMa-C-U",
    "https://lf6-drive.feishucdn.com/object/1000/box-file/16d92e417fc84c14a36ca527dbefc0a7jXKVA4GfHdw",
    "https://lf26-drive.feishucdn.com/object/1000/box-file/e9c4fa85e96e44bf9104965e61236f17Gq5pZCKXIxk",
    "https://lf6-drive.feishucdn.com/object/1000/box-file/1ce409f122724f619af7b1f21dbb1ce9joS5aHqe3fM",
    "https://lf3-drive.feishucdn.com/object/1000/box-file/540f6e7c78d547fb9e78ef4f38237575NVW8oUqvkx8",
    "https://lf6-drive.feishucdn.com/object/1000/box-file/058c531247264f8fbab6cc4e3c932fb0DLDuSZF34NI",
    "https://lf3-drive.feishucdn.com/object/1000/box-file/4ea2b87c235549019cac0f4cf85ea51fXo5IgC1VSvM",
    "https://lf6-drive.feishucdn.com/object/1000/box-file/60e9d6082a9743298c9021304735996dMNs9w-T2JBU",
    "https://lf3-drive.feishucdn.com/object/1000/box-file/ed5eefd9cc62404e92bc32d807a71c08jT5eVBmGBUU",
    "https://lf6-drive.feishucdn.com/object/1000/box-file/31f0e31fa5f64eb8aad2aa38161ee4426RoEse_D8NA",
    "https://lf26-drive.feishucdn.com/object/1000/box-file/bd0c5da255904013bc9efd20218cedb3H4ohh7yaxVQ",
    "https://lf26-drive.feishucdn.com/object/1000/box-file/ad959218e934434aab7fa3e83bda3b84M5g1LSOlkqU",
    "https://lf3-drive.feishucdn.com/object/1000/box-file/355b7ae06dd148ddba80cd0c24937e17DTOvBD6qnR0",
    "https://lf3-drive.feishucdn.com/object/1000/box-file/a8dbdc15b9f7427ca18702f3e8365ea1IMuYCq8hH_s",
    "https://lf26-drive.feishucdn.com/object/1000/box-file/dbb3b471c8d44dbbb41b3352cb3373d4QyCT1pNKln4",
    "https://lf6-drive.feishucdn.com/object/1000/box-file/e20daca609b24ef98aaf07d02a6c60f03VRC7fvT_7Q",
    "https://lf26-drive.feishucdn.com/object/1000/box-file/49956c94fe7c4fcd8c1d1c464b216337Pa7AIsVKQ3M",
    "https://lf6-drive.feishucdn.com/object/1000/box-file/e767502685154e84a5a6b82b4a5a3222CFZI9rwUWJo",
    "https://lf3-drive.feishucdn.com/object/1000/box-file/7c0b2df78ebd4badb355ee0430b5d9adh7Hpw89zmwE",
    "https://lf26-drive.feishucdn.com/object/1000/box-file/a9993c3b8bf8479ea220ba53e9269673zfLBMayQ9Cc",
    "https://lf3-drive.feishucdn.com/object/1000/box-file/b4c90d5913424e37862ff9f9c8bc9d44aBxqZ6Qu_Xo",
    "https://lf26-drive.feishucdn.com/object/1000/box-file/7f05e63315ff4592ba666f84aa3eb4bbIrwjQABMLOo",
    "https://lf6-drive.feishucdn.com/object/1000/box-file/b0ad15f32bea431c8069b84cb99e807fvCMaPnE6UW4",
    "https://lf3-drive.feishucdn.com/object/1000/box-file/082f2967d0df43f78f07d4c7d989d3666kMuTa-9x04",
    "https://lf26-drive.feishucdn.com/object/1000/box-file/0d1ea2288285425881e46089d85b01f7nKVsQDqcskk",
    "https://lf26-drive.feishucdn.com/object/1000/box-file/148641b7d7aa41888f019eeba16dfd31-6e_eedyg9A",
    "https://lf26-drive.feishucdn.com/object/1000/box-file/f7fd6ee943ba48e893121452a0f0c4a3utYnXaXRWFU",
    "https://lf26-drive.feishucdn.com/object/1000/box-file/94b6b3f830c94dc7a11c01ac3e076505jnGRS2Hy5js",
    "https://lf26-drive.feishucdn.com/object/1000/box-file/430e9bc4a4034edd8399f991c9552627mTPSRP7XT-U",
    "https://lf6-drive.feishucdn.com/object/1000/box-file/7d1fbd51eea44444bce7e1a580ee17adYqL8rGGKZDc",
    "https://lf26-drive.feishucdn.com/object/1000/box-file/1bf338cc30d8451c887d86e55100e96abxZXzx0Ag2g",
    "https://lf6-drive.feishucdn.com/object/1000/box-file/8cf4e777fda44ca59c8b0261ffb0576cCQEft1PQZ8A",
    "https://lf3-drive.feishucdn.com/object/1000/box-file/e523425c46ca46998104ba60827bb646__BnsJwkzQg",
    "https://lf3-drive.feishucdn.com/object/1000/box-file/d19e907a6f5440b7a50e03e45c80f6d9rKvEqmDcY98",
    "https://lf26-drive.feishucdn.com/object/1000/box-file/28dd93baec5840b9b777a9e73d3e837bFggbWDPzBgo",
    "https://lf3-drive.feishucdn.com/object/1000/box-file/0c2bf2f6d7fe43468ed6a853ee7f7a8euDqHaNSvXv4",
    "https://lf6-drive.feishucdn.com/object/1000/box-file/de52f6a48dcc4cf48d0a08aa1592b331A-UHxaixoTQ",
    "https://lf6-drive.feishucdn.com/object/1000/box-file/4531a27f7efb4dd99f9e531a51d9f78drHXG3MXr_TI",
    "https://lf3-drive.feishucdn.com/object/1000/box-file/6298e4e27d5c4e34ae35ea58ad8976ccmIMpLcQI_zI",
    "https://lf6-drive.feishucdn.com/object/1000/box-file/ded6fb50e1ce463799a64d883045b001xxmdAIWzWi4",
    "https://lf3-drive.feishucdn.com/object/1000/box-file/8a55d337261f43a987a7ee3884cef523s5_qL16XYf4",
    "https://lf26-drive.feishucdn.com/object/1000/box-file/a0ffe0b6e2354e00aff4e83d916ff541dEO13JGRLsg",
    "https://lf3-drive.feishucdn.com/object/1000/box-file/b6df1d2746f4459dac907d7a3722038fr5QY-nLq2a0",
    "https://lf26-drive.feishucdn.com/object/1000/box-file/43e0b22dcfd1430895b0d39d057ffca6NE0cmQWZREo",
    "https://lf3-drive.feishucdn.com/object/1000/box-file/63912617ae8e40dc80d6be32ad9aee5exrgHftXo9t4",
    "https://lf6-drive.feishucdn.com/object/1000/box-file/82ef1c6723884c20896e5ef1bdf896a59kyXz-cUej8",
    "https://lf6-drive.feishucdn.com/object/1000/box-file/ec60b20111b84601b1d9eabb50a12b04oesFZsK1T2M",
    "https://lf3-drive.feishucdn.com/object/1000/box-file/lWqmsul4xk4",
    "https://lf3-drive.feishucdn.com/object/1000/box-file/039404bf9c2e4f0db877db3c24a24b03Rn4VsYxMIL0",
    "https://lf3-drive.feishucdn.com/object/1000/box-file/75a02d66f14f466db0b1c362a7ddefe1JLDWLjjMSLw",
    "https://lf26-drive.feishucdn.com/object/1000/box-file/a662459193544594a3fa2238048925a87APEtaoq-JI",
    "https://lf3-drive.feishucdn.com/object/1000/box-file/9b97e266f495436faa0d6dea746eb932JCXR3AU7ubM",
    "https://lf3-drive.feishucdn.com/object/1000/box-file/cdd6d9cda5e043e3b75a08450724f30c2_AqNzE3J6E",
    "https://lf3-drive.feishucdn.com/object/1000/box-file/5ad121acb30948689a6d6f9cbc4686b3xoAjTBFa8iE",
    "https://lf6-drive.feishucdn.com/object/1000/box-file/e3220e33b569489ea81572c4b577355cJHv4Gim_dnE"
]

output_dir = r"e:\PycharmProjects\pythonProject\feishu_images"
os.makedirs(output_dir, exist_ok=True)

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/149.0.0.0 Safari/537.36",
    "Referer": "https://hf7l9aiqzx.feishu.cn/"
}

for i, url in enumerate(urls):
    try:
        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code == 200:
            file_path = os.path.join(output_dir, f"image_{i+1}.png")
            with open(file_path, "wb") as f:
                f.write(response.content)
            print(f"Downloaded {file_path}")
        else:
            print(f"Failed to download {url}: {response.status_code}")
    except Exception as e:
        print(f"Error downloading {url}: {e}")

print(f"Finished downloading images to {output_dir}")
