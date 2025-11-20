import streamlit as st
import base64
from openai import OpenAI
import os

# 页面配置
st.set_page_config(page_title="AI 视觉提示词反推专家", layout="wide")

# 标题与简介
st.title("🎨 AI 图像反推提示词生成器")
st.markdown("""
此工具模拟**专业 AI 提示词工程师**的思维，分析您上传的图片，
从**主体、构图、光影**等多维度进行拆解，并生成可直接使用的深度绘图 Prompt。
""")

# 侧边栏配置
with st.sidebar:
    st.header("配置")
    api_key = st.text_input("请输入 OpenAI API Key", type="password")
    st.markdown("---")
    st.markdown("**分析维度：**\n- 🖼️ 主体细节\n- 🌿 前中后景\n- 📐 构图与视角\n- 💡 光影与氛围")

# 图片转 Base64 函数
def encode_image(uploaded_file):
    return base64.b64encode(uploaded_file.getvalue()).decode('utf-8')

# 核心分析函数
def analyze_image(base64_image, api_key):
    client = OpenAI(api_key=api_key)
    
    # 这里的 Prompt 是核心，严格遵循了你的要求
    system_instruction = """
    你是一位专业的AI图像生成提示词工程师。请详细描述这张图像主体、前景、中景、背景、构图、视觉引导、光影氛围等细节并创作出具有深度图像提示词。

    要求：
    1. 使用中文回复。
    2. 忽略图像中的任何水印、Logo或无关文字。
    3. 不要出现无关的闲聊、开头语或结束语。
    4. 不需要总结。
    5. 限制在800字以内。
    
    输出格式请按以下结构：
    【视觉分析】
    - 主体：...
    - 环境与层次（前/中/后景）：...
    - 构图与视角：...
    - 光影与氛围：...

    【深度提示词 (Prompt)】
    (在此处生成一段高浓缩、形容词丰富的提示词，包含艺术风格、渲染引擎关键词等)
    """

    response = client.chat.completions.create(
        model="gpt-4o", # 使用具有视觉能力的模型
        messages=[
            {
                "role": "system",
                "content": "你是一个精通视觉艺术和Prompt Engineering的AI助手。"
            },
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": system_instruction},
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/jpeg;base64,{base64_image}"
                        },
                    },
                ],
            }
        ],
        max_tokens=1000,
    )
    return response.choices[0].message.content

# 主界面逻辑
uploaded_file = st.file_uploader("上传一张图片 (支持 JPG/PNG)", type=["jpg", "jpeg", "png"])

if uploaded_file is not None:
    # 显示图片
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.image(uploaded_file, caption="已上传图片", use_column_width=True)
    
    with col2:
        if api_key:
            if st.button("开始分析提示词", type="primary"):
                with st.spinner('正在像艺术家一样审视这张照片...'):
                    try:
                        # 处理图片并调用 API
                        base64_image = encode_image(uploaded_file)
                        result = analyze_image(base64_image, api_key)
                        
                        st.success("分析完成！")
                        st.markdown("### 📝 分析结果")
                        st.markdown(result)
                        
                        # 提供一键复制功能的文本框
                        st.text_area("复制结果", value=result, height=300)
                        
                    except Exception as e:
                        st.error(f"发生错误: {str(e)}")
        else:
            st.warning("请在侧边栏输入 API Key 以开始使用。")