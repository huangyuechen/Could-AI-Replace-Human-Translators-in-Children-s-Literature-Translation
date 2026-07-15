"""
1. Prompt:我已成功接入DeepSeek的API。我现在想完成的任务是：我有一个文件夹里有187份英文txt文件，我想用API的方法获得英文译本，如何操作。
2. 本代码的主要任务：
    （1）通过DeepSeek、Kimi等大语言模型获取英译汉文本（LLMsMT）。
    （2）批量进行翻译任务，批量得到翻译结果，翻译得到的txt文件放到指定文件夹中。
3. 其他：从官网给的基础的接口文档来看，DeepSeek和Kimi的接口方法基本一致。需要注意的修改事项写到注释中。
"""

import os
from openai import OpenAI
from time import sleep


# 配置DeepSeek API/Kimi API【密钥保存在桌面的txt文件中。】
# 这里写了两个版本，可以随用随切。

'''
# Kimi版
client = OpenAI(api_key="YOUR KEY", base_url="https://api.moonshot.cn/v1")   
model = "moonshot-v1-32k"
'''

'''
# Deepseek版
client = OpenAI(api_key="YOUR KEY", base_url="https://api.deepseek.com")   
model = "deepseek-chat"
'''

'''
# Qwen版
client = OpenAI(api_key="YOUR KEY", 
base_url="https://dashscope.aliyuncs.com/compatible-mode/v1")   
model = "qwen3-max"
'''

# 设置翻译文件夹路径
source_folder = "SOURCE FOLDER'S ADDRESS"  # 替换为你的英文TXT文件夹路径
output_folder = "TARGET FOLDER'S ADDRESS" # 翻译后文件保存路径

# 创建输出文件夹（如果不存在）
os.makedirs(output_folder, exist_ok=True)

def translate_text(text):
    """
    调用大语言模型的API翻译文本
    """
    try:
        response = client.chat.completions.create(
            model=model,
            messages=[  #prompt语句可以根据你的要求更改
                {"role": "system", "content": "你是一名专业的翻译，擅长将汉语准确、流畅地翻译成英语。"},    # 别忘了改翻译方向！！！！
                {"role": "user", "content": f"请将以下汉语内容翻译成英语：\n\n{text}"}
            ],
            temperature=0.5  # DeepSeek官方文件建议翻译任务的temperature设置为1.3。具体设置多少temprature要去官网看。KIMI不允许超过1.
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"翻译出错: {str(e)}")
        return None
    

def process_files():
    """
    处理文件夹中的所有TXT文件    """
    # 获取所有TXT文件
    txt_files = [f for f in os.listdir(source_folder) if f.endswith('.txt')]
    total_files = len(txt_files)
    
    print(f"找到 {total_files} 个TXT文件需要处理")
    
    for index, filename in enumerate(txt_files, 1):
        print(f"正在处理文件 {index}/{total_files}: {filename}")
        
        # 读取文件内容
        file_path = os.path.join(source_folder, filename)
        with open(file_path, 'r', encoding='utf-8') as file:
            content = file.read()
        
        if not content.strip():
            print(f"文件 {filename} 为空，跳过")
            continue
        
        # 处理长文本：分割成较短段落
        max_chunk_size = 6000  # 适当限制每次请求的文本长度
        translated_content = ""
        
        if len(content) > max_chunk_size:
            print("文本较长，进行分块翻译...")
            # 简单按句子分割（实际应用可能需要更复杂的分割逻辑）
            chunks = [content[i:i+max_chunk_size] for i in range(0, len(content), max_chunk_size)]
            
            for i, chunk in enumerate(chunks):
                print(f"翻译块 {i+1}/{len(chunks)}")
                translated_chunk = translate_text(chunk)
                if translated_chunk:
                    translated_content += translated_chunk
                sleep(1)  # 添加延迟避免API限流
        else:
            translated_content = translate_text(content)
        
        if translated_content:
            # 保存翻译结果
            output_filename = f"{os.path.splitext(filename)[0]}_Qwen.txt"
            output_path = os.path.join(output_folder, output_filename)
            
            with open(output_path, 'w', encoding='utf-8') as output_file:
                output_file.write(translated_content)
            
            print(f"已保存翻译文件: {output_filename}")
        else:
            print(f"文件 {filename} 翻译失败")
        
        print()  # 空行分隔不同文件处理进度
        sleep(1)  # 请求间添加延迟，避免触发API速率限制
    
    

if __name__ == "__main__":
    process_files()
    print("批量翻译任务完成！")