#!/usr/bin/env python3
"""
Diagnóstico da Máquina para AI Jail v2.0
Analisa recursos disponíveis e recomenda configurações ótimas.
Execute: python diagnose_machine.py
"""

import os
import sys
import shutil
import subprocess
import psutil
import json
from pathlib import Path

def diagnose():
    print("\n" + "="*60)
    print("🔬 DIAGNÓSTICO DA MÁQUINA — AI Jail v2.0")
    print("="*60)
    
    results = {}
    
    # 1. RAM
    mem = psutil.virtual_memory()
    print(f"\n📊 MEMÓRIA RAM:")
    print(f"   Total: {mem.total / (1024**3):.1f} GB")
    print(f"   Disponível: {mem.available / (1024**3):.1f} GB")
    
    if mem.total < 6 * 1024**3:
        print("   ⚠️ RAM < 6GB: Recomendo usar apenas deepseek-coder:1.3b")
        results['recommended_model'] = 'deepseek-coder:1.3b'
    elif mem.total < 12 * 1024**3:
        print("   ✅ RAM 6-12GB: deepseek-coder:6.7b viável (Q4_K_M)")
        results['recommended_model'] = 'deepseek-coder:6.7b'
    
    # 2. CPU
    cpu_count = psutil.cpu_count()
    cpu_freq = psutil.cpu_freq()
    print(f"\n🖥️ CPU:")
    print(f"   Cores: {cpu_count}")
    if cpu_freq:
        print(f"   Frequência: {cpu_freq.max:.0f} MHz")
    print(f"   Uso atual: {psutil.cpu_percent(interval=1)}%")
    
    # 3. Disco
    disk = shutil.disk_usage(Path.home())
    print(f"\n💾 DISCO:")
    print(f"   Total: {disk.total / (1024**3):.1f} GB")
    print(f"   Livre: {disk.free / (1024**3):.1f} GB")
    
    # 4. Ollama
    print(f"\n🤖 OLLAMA:")
    try:
        result = subprocess.run(['ollama', 'list'], capture_output=True, text=True, timeout=10)
        print(f"   Modelos instalados:\n{result.stdout}")
    except FileNotFoundError:
        print("   ❌ Ollama não encontrado. Instale: curl -fsSL https://ollama.ai/install.sh | sh")
        results['ollama_installed'] = False
    except subprocess.TimeoutExpired:
        print("   ⚠️ Comando ollama list timeout")
    
    # 5. Docker
    print(f"\n🐳 DOCKER:")
    try:
        result = subprocess.run(['docker', '--version'], capture_output=True, text=True, timeout=5)
        print(f"   ✅ {result.stdout.strip()}")
        results['docker_installed'] = True
    except FileNotFoundError:
        print("   ⚠️ Docker não encontrado (opcional)")
        results['docker_installed'] = False
    
    # 6. DE (Desktop Environment)
    print(f"\n🪟 AMBIENTE GRÁFICO:")
    de = os.environ.get('XDG_CURRENT_DESKTOP', 'Desconhecido')
    print(f"   DE: {de}")
    if 'KDE' in de or 'Plasma' in de:
        print("   ⚠️ KDE Plasma detectado — considere usar window manager leve (i3/sway)")
        print("      para liberar ~500MB-1GB de RAM durante sessões do agente")
    
    # 7. Swap
    swap = psutil.swap_memory()
    print(f"\n🔄 SWAP:")
    print(f"   Total: {swap.total / (1024**3):.1f} GB")
    print(f"   Em uso: {swap.used / (1024**3):.1f} GB")
    if swap.total < 4 * 1024**3:
        print("   ⚠️ Swap < 4GB: Recomendo aumentar para evitar OOM Killer")
    
    # 8. Recomendações finais
    print(f"\n💡 RECOMENDAÇÕES FINAIS:")
    print(f"   Modelo recomendado: {results.get('recommended_model', 'deepseek-coder:6.7b')}")
    print(f"   num_ctx recomendado: {8192 if mem.total > 8*1024**3 else 4096}")
    print(f"   num_threads: {cpu_count - 1 if cpu_count > 2 else cpu_count}")
    print(f"   Usar Docker: {'Sim' if results.get('docker_installed') else 'Não (modo host)'}")
    
    return results

if __name__ == '__main__':
    diagnose()