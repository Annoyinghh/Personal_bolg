"""
电信和移动网络适配配置程序 - GUI版本
"""

import tkinter as tk
from tkinter import ttk, messagebox
import threading
from network_config import NetworkAdapter, NetworkType, NETWORK_CONFIGS


class NetworkConfigGUI:
    """网络配置GUI界面"""
    
    def __init__(self):
        self.adapter = NetworkAdapter()
        self.root = tk.Tk()
        self.root.title("网络适配配置工具")
        self.root.geometry("500x450")
        self.root.resizable(False, False)
        
        self.setup_ui()
        self.refresh_info()
    
    def setup_ui(self):
        """设置界面"""
        # 标题
        title_frame = ttk.Frame(self.root, padding=10)
        title_frame.pack(fill=tk.X)
        ttk.Label(title_frame, text="电信/移动网络适配配置", 
                  font=("微软雅黑", 14, "bold")).pack()
        
        # 网络信息区域
        info_frame = ttk.LabelFrame(self.root, text="当前网络信息", padding=10)
        info_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.ip_var = tk.StringVar(value="检测中...")
        self.type_var = tk.StringVar(value="检测中...")
        
        ttk.Label(info_frame, text="IP地址:").grid(row=0, column=0, sticky=tk.W)
        ttk.Label(info_frame, textvariable=self.ip_var).grid(row=0, column=1, sticky=tk.W, padx=10)
        ttk.Label(info_frame, text="网络类型:").grid(row=1, column=0, sticky=tk.W)
        ttk.Label(info_frame, textvariable=self.type_var).grid(row=1, column=1, sticky=tk.W, padx=10)
        
        ttk.Button(info_frame, text="刷新", command=self.refresh_info).grid(row=0, column=2, rowspan=2, padx=10)
        
        # 网络接口选择
        iface_frame = ttk.LabelFrame(self.root, text="网络接口", padding=10)
        iface_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.iface_var = tk.StringVar()
        self.iface_combo = ttk.Combobox(iface_frame, textvariable=self.iface_var, state="readonly", width=40)
        self.iface_combo.pack(side=tk.LEFT, padx=5)
        ttk.Button(iface_frame, text="刷新接口", command=self.refresh_interfaces).pack(side=tk.LEFT, padx=5)
        
        # 配置选择区域
        config_frame = ttk.LabelFrame(self.root, text="网络配置", padding=10)
        config_frame.pack(fill=tk.X, padx=10, pady=5)
        
        btn_frame = ttk.Frame(config_frame)
        btn_frame.pack(fill=tk.X)
        
        ttk.Button(btn_frame, text="应用电信配置", width=15,
                   command=lambda: self.apply_config(NetworkType.CHINA_TELECOM)).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="应用移动配置", width=15,
                   command=lambda: self.apply_config(NetworkType.CHINA_MOBILE)).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="应用联通配置", width=15,
                   command=lambda: self.apply_config(NetworkType.CHINA_UNICOM)).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(config_frame, text="恢复自动获取DNS", 
                   command=self.set_auto_dns).pack(pady=10)
        
        # 配置详情
        detail_frame = ttk.LabelFrame(self.root, text="配置详情", padding=10)
        detail_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.detail_text = tk.Text(detail_frame, height=5, width=55)
        self.detail_text.pack()
        self.show_config_details()
        
        # 测试区域
        test_frame = ttk.LabelFrame(self.root, text="网络测试", padding=10)
        test_frame.pack(fill=tk.X, padx=10, pady=5)
        
        test_btn_frame = ttk.Frame(test_frame)
        test_btn_frame.pack(fill=tk.X)
        
        ttk.Button(test_btn_frame, text="测试连接", command=self.test_connection).pack(side=tk.LEFT, padx=5)
        ttk.Button(test_btn_frame, text="测量延迟", command=self.measure_latency).pack(side=tk.LEFT, padx=5)
        
        self.status_var = tk.StringVar(value="就绪")
        ttk.Label(test_frame, textvariable=self.status_var).pack(pady=5)
        
        # 初始化接口列表
        self.refresh_interfaces()
    
    def refresh_info(self):
        """刷新网络信息"""
        def task():
            ip = self.adapter.get_current_ip() or "未知"
            net_type = self.adapter.detect_network_type().value
            self.ip_var.set(ip)
            self.type_var.set(net_type)
        
        threading.Thread(target=task, daemon=True).start()
    
    def refresh_interfaces(self):
        """刷新网络接口列表"""
        interfaces = self.adapter.get_network_interfaces()
        self.iface_combo['values'] = interfaces
        if interfaces:
            self.iface_combo.current(0)
    
    def show_config_details(self):
        """显示配置详情"""
        self.detail_text.delete(1.0, tk.END)
        details = []
        for net_type, config in NETWORK_CONFIGS.items():
            details.append(f"{config.name}:")
            details.append(f"  主DNS: {config.dns_primary}")
            details.append(f"  备DNS: {config.dns_secondary}")
            details.append(f"  APN: {config.apn}")
            details.append("")
        self.detail_text.insert(tk.END, "\n".join(details))
    
    def apply_config(self, network_type: NetworkType):
        """应用网络配置"""
        interface = self.iface_var.get()
        if not interface:
            messagebox.showwarning("警告", "请先选择网络接口")
            return
        
        self.status_var.set(f"正在应用 {network_type.value} 配置...")
        
        def task():
            success = self.adapter.apply_config(network_type, interface)
            if success:
                self.status_var.set(f"{network_type.value} 配置应用成功")
                messagebox.showinfo("成功", f"{network_type.value} 配置已应用")
            else:
                self.status_var.set("配置应用失败")
                messagebox.showerror("错误", "配置应用失败，请以管理员身份运行")
        
        threading.Thread(target=task, daemon=True).start()
    
    def set_auto_dns(self):
        """设置自动获取DNS"""
        interface = self.iface_var.get()
        if not interface:
            messagebox.showwarning("警告", "请先选择网络接口")
            return
        
        def task():
            success = self.adapter.set_auto_dns(interface)
            if success:
                self.status_var.set("已恢复自动获取DNS")
                messagebox.showinfo("成功", "已恢复自动获取DNS")
            else:
                self.status_var.set("设置失败")
                messagebox.showerror("错误", "设置失败，请以管理员身份运行")
        
        threading.Thread(target=task, daemon=True).start()
    
    def test_connection(self):
        """测试网络连接"""
        self.status_var.set("正在测试连接...")
        
        def task():
            results = self.adapter.test_connection()
            success_count = sum(1 for v in results.values() if v)
            total = len(results)
            
            result_text = "\n".join([
                f"{host}: {'成功' if ok else '失败'}" 
                for host, ok in results.items()
            ])
            
            self.status_var.set(f"连接测试完成: {success_count}/{total} 成功")
            messagebox.showinfo("测试结果", result_text)
        
        threading.Thread(target=task, daemon=True).start()
    
    def measure_latency(self):
        """测量网络延迟"""
        self.status_var.set("正在测量延迟...")
        
        def task():
            latency = self.adapter.measure_latency()
            if latency:
                self.status_var.set(f"平均延迟: {latency}ms")
                messagebox.showinfo("延迟测试", f"平均延迟: {latency}ms")
            else:
                self.status_var.set("延迟测量失败")
                messagebox.showerror("错误", "延迟测量失败")
        
        threading.Thread(target=task, daemon=True).start()
    
    def run(self):
        """运行程序"""
        self.root.mainloop()


if __name__ == "__main__":
    app = NetworkConfigGUI()
    app.run()
