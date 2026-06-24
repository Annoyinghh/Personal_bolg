// ==UserScript==
// @name         网页搜题助手 (潜行双发版 + 自动降级轮询)
// @namespace    http://tampermonkey.net/
// @version      0.9
// @description  极致隐蔽，自带硅基流动与ModelScope双通道，且支持模型按顺序轮询。
// @author       YourName
// @match        *://*/*
// @match        *://*.ceping.com/*
// @grant        GM_xmlhttpRequest
// @grant        GM_addStyle
// @connect      *
// ==/UserScript==

(function() {
    'use strict';

    // ======= 随机化 UI ID 防检测 =======
    const prefix = "stealth_" + Math.random().toString(36).substring(2, 8);
    
    // ======= API 配置通道 =======
    const apis = [
        {
            name: "硅基流动",
            url: "https://api.siliconflow.cn/v1/chat/completions",
            key: "sk-vqgtpidukiklkhbeiojfhhyrzimlevdavhcibyfdabwtvmac", 
            model: ["Qwen/Qwen2.5-7B-Instruct"] 
        },
        {
            name: "ModelScope",
            url: "https://api-inference.modelscope.cn/v1/chat/completions",
            key: "ms-faca77c4-5524-4695-96b7-3ef44e2baae4",          
            // ★核心改进：将这里改为了数组！它会按照顺序一个一个试，直到找到没报错的模型为止！
            // 把适合答题的 Instruct（指令）后缀模型排在前面，基础模型排在后面兜底
            model: [
                "Qwen/Qwen3-Next-80B-A3B-Instruct",
                "Qwen/Qwen3-Coder-30B-A3B-Instruct",
                "Qwen/Qwen3.5-35B-A3B",
                "Qwen/Qwen3-30B-A3B",
                "Qwen/Qwen3.5-27B",
                "Qwen/Qwen3-14B"
            ]
        }
    ];
    // 默认进入页面直接切到 ModelScope
    let currentApi = 1; 

    // ======= 1. 注入潜行者 UI =======
    const panelHTML = `
        <div id="${prefix}_wrapper" style="position: fixed; top: 30%; right: 5px; z-index: 2147483647; transition: all 0.3s ease;">
            <div id="${prefix}_dot" style="width: 15px; height: 15px; background: rgba(0,0,0,0.15); border-radius: 50%; cursor: pointer;"></div>
            <div id="${prefix}_panel" style="display: none; width: 280px; background: rgba(255,255,255,0.95); border: 1px solid rgba(0,0,0,0.2); border-radius: 6px; box-shadow: 0 4px 12px rgba(0,0,0,0.15); font-family: sans-serif; padding: 10px;">
                <div style="font-size: 11px; color: #666; display: flex; justify-content: space-between; margin-bottom: 8px;">
                    <span id="${prefix}_api_indicator">使用: ModelScope</span>
                    <button id="${prefix}_btn_switch" style="font-size: 10px; cursor: pointer; border: 1px solid #ccc; background: #eee; padding: 2px 6px; border-radius: 3px;">切换引擎</button>
                </div>
                <textarea id="${prefix}_question" style="width: 100%; height: 60px; font-size: 12px; margin-bottom: 5px; padding: 5px; box-sizing: border-box; resize: none; border: 1px solid #ccc;" placeholder="鼠标划选文字后点击抓取，或直接在此粘贴..."></textarea>
                <div style="display: flex; gap: 5px; margin-bottom: 5px;">
                    <button id="${prefix}_btn_extract" style="flex: 1; padding: 5px; font-size: 12px; border: 1px solid #ccc; cursor: pointer; background: #fafafa;">抓取文字</button>
                    <button id="${prefix}_btn_search" style="flex: 1; padding: 5px; font-size: 12px; border: none; cursor: pointer; background: #27ae60; color: white; font-weight: bold; border-radius: 3px;">静默分析</button>
                </div>
                <textarea id="${prefix}_answer" style="width: 100%; height: 160px; font-size: 12px; color: #222; padding: 5px; box-sizing: border-box; resize: none; border: 1px solid #ccc; background: rgba(255,255,255,0.8);" placeholder="等待指令..."></textarea>
            </div>
        </div>
    `;
    document.body.insertAdjacentHTML('beforeend', panelHTML);

    const wrapper = document.getElementById(`${prefix}_wrapper`);
    const dot = document.getElementById(`${prefix}_dot`);
    const panel = document.getElementById(`${prefix}_panel`);
    const btnSwitch = document.getElementById(`${prefix}_btn_switch`);
    const apiIndicator = document.getElementById(`${prefix}_api_indicator`);
    const questionText = document.getElementById(`${prefix}_question`);
    const answerText = document.getElementById(`${prefix}_answer`);

    let hoverTimeout;
    wrapper.addEventListener('mouseenter', () => {
        hoverTimeout = setTimeout(() => {
            dot.style.display = 'none';
            panel.style.display = 'block';
        }, 300);
    });
    wrapper.addEventListener('mouseleave', () => {
        clearTimeout(hoverTimeout);
        dot.style.display = 'block';
        panel.style.display = 'none';
    });

    btnSwitch.addEventListener('click', () => {
        currentApi = currentApi === 0 ? 1 : 0;
        apiIndicator.innerText = "使用: " + apis[currentApi].name;
    });

    const getSelectionData = () => {
        let selection = window.getSelection().toString().trim();
        
        // 如果主页面没拉到，尝试去遍历如果有iframe页面的拖拽文字（例如嵌套情况）
        if (!selection) {
            try {
                const iframes = document.querySelectorAll('iframe');
                for (let i = 0; i < iframes.length; i++) {
                    const iframeWindow = iframes[i].contentWindow;
                    if (iframeWindow) {
                        const iframeSelection = iframeWindow.getSelection().toString().trim();
                        if (iframeSelection) {
                            selection = iframeSelection;
                            break;
                        }
                    }
                }
            } catch (e) { /* 忽略跨域iframe报错 */ }
        }

        if (selection) {
            questionText.value = selection;
        } else {
            // ==========================================
            // 极致版霸王硬上弓：对付各种深层嵌套保护
            // ==========================================
            let fullText = "";
            
            // 1. 获取主页面文本
            fullText += document.body.innerText + "\n";
            
            // 2. 尝试遍历所有 iframe 强行拔出文本 (有些文档阅读器或试卷被塞进iframe里)
            try {
                const iframes = document.querySelectorAll('iframe');
                iframes.forEach(iframe => {
                     try {
                         const idoc = iframe.contentDocument || iframe.contentWindow.document;
                         if (idoc && idoc.body) {
                             fullText += idoc.body.innerText + "\n";
                         }
                     } catch(e) {} // 跨域时无视
                });
            } catch (e) {}

            questionText.value = fullText.replace(/\n\s*\n/g, '\n').substring(0, 4000);
        }
    };
    document.getElementById(`${prefix}_btn_extract`).addEventListener('click', getSelectionData);

    document.addEventListener('keydown', (e) => {
        if (e.altKey && e.key.toLowerCase() === 'x') getSelectionData();
    });

    document.getElementById(`${prefix}_btn_search`).addEventListener('click', () => {
        const question = questionText.value;
        if (!question.trim()) return;

        const currentConfig = apis[currentApi];
        
        // 如果填入的是数组，则采用轮询降级机制；如果是写死的字符串，也裹进数组里方便统一
        let modelsToTry = [];
        if (Array.isArray(currentConfig.model)) {
             modelsToTry = [...currentConfig.model];
        } else {
             modelsToTry = [currentConfig.model];
        }

        const tryNextModel = (modelIndex) => {
            // 如果所有的模型都轮了一遍全报错
            if (modelIndex >= modelsToTry.length) {
                answerText.value += "\n\n❌ 抱歉，所有备用模型均无权限或请求失败，请检查账户或刷新重试。";
                return;
            }

            const modelName = modelsToTry[modelIndex];
            answerText.value = `运行中 [${currentConfig.name}]\n当前测试模型 (${modelIndex + 1}/${modelsToTry.length}): ${modelName}\n...`;

            const requestData = {
                model: modelName, 
                messages: [
                    {
                        role: "system", 
                        content: "你是一个顶级的考试与编程引擎。1.若是选择/填空：直接给出最终答案和一句话核心解析。2.若是编程题：用主流语言（如Python/C++/Java）给出最稳妥、能直接运行的核心代码实现，并在必要处加上简单的中文注释。3.【极其重要】如果用户输入的题目信息不完整（比如只有数据范围，没有题目正文），请尝试做推测解答，但必须同时提示用户“题干残缺，代码仅供参考，请重新划选完整题目文字返回”。"
                    },
                    { role: "user", content: question }
                ],
                temperature: 0.1
            };

            GM_xmlhttpRequest({
                method: "POST",
                url: currentConfig.url,
                headers: {
                    "Content-Type": "application/json",
                    "Authorization": `Bearer ${currentConfig.key}`
                },
                data: JSON.stringify(requestData),
                onload: function(response) {
                    if (response.status === 200) {
                        try {
                            const resJson = JSON.parse(response.responseText);
                            // 如果成功了，不仅显示答案，顺便也在顶部标注一下到底是哪个模型立了功
                            answerText.value = `✅ 成功! (模型: ${modelName})\n\n答:` + resJson.choices[0].message.content; 
                        } catch (e) {
                            answerText.value = "JSON解析失败:\n" + response.responseText;
                        }
                    } else {
                        // 只要没返回200，说明模型不在池子里、或是报了 400 403 限流等错，自动接力下一个！
                        console.log(`[模型 ${modelName} 失败，自动重试下一个...] 原因: `, response.responseText);
                        tryNextModel(modelIndex + 1);
                    }
                },
                onerror: function(err) {
                    answerText.value = "网络断开或被拦截，无法发出请求。";
                }
            });
        };

        // 从清单里的第0个模型开始试
        tryNextModel(0);
    });
})();
