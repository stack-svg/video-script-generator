from flask import Flask, request
import requests
import json
import time
from datetime import datetime

app = Flask(__name__)

# 配置部分
DEEPSEEK_API_KEY = "sk-5fbcf195e2444d34b4641bebe2ea5dae"
DEEPSEEK_API_URL = "https://api.deepseek.com/chat/completions"
USE_MOCK_MODE = False  # True改成False，开真实API

def generate_with_deepseek(prompt, api_key=None):
    """调用DeepSeek API生成内容"""
    if USE_MOCK_MODE or not api_key or api_key == "your_api_key_here":
        print("⚠️  使用模拟模式")
        time.sleep(1)
        
        mock_scripts = {
            "探店": """【0-3秒】镜头从招牌快速拉近
台词："这家店我吃了五年，今天必须曝光！"
【3-10秒】展示菜品特写
台词："你看这个分量，这个色泽，老板说每天只卖100碗。"
【10-15秒】对着镜头指屏幕
台词："地址在左下角，不好吃你来打我！"
""",
            "知识科普": """【0-3秒】提出问题
台词："为什么冬天更容易感冒？"
【3-10秒】动画/图示解释
台词："其实是因为室内空气干燥，病毒更容易传播。"
【10-15秒】给出建议
台词："记住这三点，让你远离感冒困扰！"
""",
            "产品种草": """【0-3秒】展示痛点
台词："脸干到起皮？用这个！"
【3-10秒】展示产品效果
台词："一抹化水，看这个滋润度..."
【10-15秒】引导购买
台词："限时优惠，点击下方链接！"
"""
        }
        
        for script_type, script in mock_scripts.items():
            if script_type in prompt:
                return script
        return mock_scripts["探店"]
    
    # 真实API调用
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    data = {
        "model": "deepseek-chat",
        "messages": [
            {"role": "system", "content": "你是一个专业的短视频脚本编导，擅长创作吸引人的短视频脚本。"},
            {"role": "user", "content": prompt}
        ],
        "max_tokens": 1000
    }
    
    try:
        response = requests.post(DEEPSEEK_API_URL, headers=headers, json=data, timeout=30)
        result = response.json()
        return result["choices"][0]["message"]["content"]
    except Exception as e:
        print(f"❌ API调用失败: {e}")
        return None

def build_prompt(script_type, topic, selling_point, duration):
    """构建给AI的提示词"""
    prompts = {
        "探店": f"""请生成一个{duration}的探店短视频脚本。
主题：{topic}
核心卖点：{selling_point}
要求：
1. 0-3秒必须有吸引人的开场
2. 包含具体的视觉描述（如：特写、全景）
3. 包含具体的台词
4. 结尾要有引导行动（如：地址在左下角）
5. 突出{selling_point}这个卖点

请按照以下格式输出：
【时间】画面描述
台词："xxx"
【时间】画面描述
台词："xxx"
...""",
        
        "知识科普": f"""请生成一个{duration}的知识科普短视频脚本。
主题：{topic}
核心要点：{selling_point}
要求：
1. 开头用问题或惊人事实吸引注意力
2. 解释要简单易懂，用生活化比喻
3. 包含具体的视觉表现建议
4. 结尾给出实用建议或总结

请按照以下格式输出：
【时间】画面描述
台词："xxx"
【时间】画面描述
台词："xxx"
...""",
        
        "产品种草": f"""请生成一个{duration}的产品种草短视频脚本。
产品：{topic}
核心卖点：{selling_point}
要求：
1. 开头展示用户痛点
2. 展示产品使用效果
3. 包含具体的视觉表现（如：前后对比）
4. 结尾要有购买引导

请按照以下格式输出：
【时间】画面描述
台词："xxx"
【时间】画面描述
台词："xxx"
..."""
    }
    
    return prompts.get(script_type, prompts["探店"])


@app.route('/')
def home():
    return '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>短视频脚本生成器</title>
        <style>
            body { font-family: Arial; max-width: 600px; margin: 50px auto; padding: 20px; }
            h1 { color: #333; }
            label { display: block; margin-top: 15px; }
            input, select, button { width: 100%; padding: 10px; margin-top: 5px; }
            button { background: #007bff; color: white; border: none; cursor: pointer; }
            button:hover { background: #0056b3; }
        </style>
    </head>
    <body>
        <h1>🎬 短视频脚本生成器</h1>
        <form action="/generate" method="post">
            <label>脚本类型：</label>
            <select name="script_type">
                <option value="探店">探店</option>
                <option value="知识科普">知识科普</option>
                <option value="产品种草">产品种草</option>
            </select>
            
            <label>主题（店名/产品名）：</label>
            <input name="topic" placeholder="如：吕梁羊杂" required>
            
            <label>核心卖点：</label>
            <input name="selling_point" placeholder="如：量大实惠" required>
            
            <label>视频时长：</label>
            <select name="duration">
                <option value="15秒">15秒</option>
                <option value="30秒">30秒</option>
                <option value="60秒">60秒</option>
            </select>
            
            <button type="submit">✨ 生成脚本</button>
        </form>
    </body>
    </html>
    '''

@app.route('/generate', methods=['POST'])
def generate():
    # 获取用户输入
    script_type = request.form['script_type']
    topic = request.form['topic']
    selling_point = request.form['selling_point']
    duration = request.form['duration']
    
    # 构建提示词
    prompt = build_prompt(script_type, topic, selling_point, duration)
    
    # 调用AI生成
    script = generate_with_deepseek(prompt, DEEPSEEK_API_KEY)
    
    if not script:
        script = "❌ 脚本生成失败，请重试"
    
    # 显示结果
    return f'''
    <!DOCTYPE html>
    <html>
    <head>
        <title>生成结果</title>
        <style>
            body {{ font-family: Arial; max-width: 800px; margin: 50px auto; padding: 20px; }}
            pre {{ background: #f5f5f5; padding: 20px; border-radius: 5px; white-space: pre-wrap; }}
            a {{ display: inline-block; margin-top: 20px; color: #007bff; }}
        </style>
    </head>
    <body>
        <h1>✅ 脚本生成成功</h1>
        <p>类型：{script_type} | 主题：{topic} | 时长：{duration}</p>
        <pre>{script}</pre>
        <a href="/">← 再生成一个</a>
    </body>
    </html>
    '''

if __name__ == '__main__':
    app.run(debug=True)