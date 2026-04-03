# translate_review.py - 独立的翻译工具
import asyncio
import sys
import os
import glob
from datetime import datetime
from pathlib import Path

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config.settings import settings
from agents.translate_agent import TranslateAgent
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def translate_existing_review():
    """翻译已生成的综述文件"""

    print("=" * 70)
    print("📝 文献综述翻译工具")
    print("   将已有的英文综述翻译成中文")
    print("=" * 70)

    # 首先列出可用的文件
    output_dir = "output"
    if os.path.exists(output_dir):
        files = glob.glob(f"{output_dir}/review_*_EN_*.md")
        if files:
            print("\n📂 发现以下英文综述文件:")
            for i, f in enumerate(files, 1):
                # 提取文件名和修改时间
                mtime = os.path.getmtime(f)
                date_str = datetime.fromtimestamp(mtime).strftime("%Y-%m-%d %H:%M")
                print(f"  {i}. {os.path.basename(f)} ({date_str})")
            print(f"  {len(files) + 1}. 手动输入路径")
            print(f"  {len(files) + 2}. 退出")

            choice = input(f"\n请选择 (1-{len(files) + 2}): ").strip()
            if choice.isdigit():
                choice_idx = int(choice)
                if 1 <= choice_idx <= len(files):
                    file_path = files[choice_idx - 1]
                    print(f"✅ 已选择: {file_path}")
                elif choice_idx == len(files) + 1:
                    file_path = input("请输入文件路径: ").strip()
                else:
                    print("👋 再见！")
                    return
            else:
                file_path = input("请输入文件路径: ").strip()
        else:
            file_path = input("请输入英文综述文件路径: ").strip()
    else:
        file_path = input("请输入英文综述文件路径: ").strip()

    # 清理路径（去除引号和多余空格）
    file_path = file_path.strip()
    if file_path.startswith('"') and file_path.endswith('"'):
        file_path = file_path[1:-1]
    if file_path.startswith("'") and file_path.endswith("'"):
        file_path = file_path[1:-1]

    # 检查文件是否存在
    if not os.path.exists(file_path):
        print(f"❌ 文件不存在: {file_path}")
        print("\n💡 提示:")
        print("   - 请确保路径正确")
        print("   - 可以使用相对路径，如: output/review_xxx.md")
        print("   - 或使用绝对路径，但不要加引号")
        return

    print(f"✅ 文件已找到: {file_path}")

    # 读取文件
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            english_review = f.read()
        print(f"📖 文件大小: {len(english_review)} 字符")
    except Exception as e:
        print(f"❌ 读取文件失败: {e}")
        return

    # 提取主题（从文件名或第一行）
    topic = input("请输入研究主题 (留空自动识别): ").strip()
    if not topic:
        # 从文件名提取
        filename = os.path.basename(file_path)
        # 格式: review_主题_EN_时间戳.md
        if filename.startswith("review_"):
            parts = filename.split("_")
            if len(parts) >= 3:
                topic = "_".join(parts[1:-2])
        if not topic:
            # 从文件第一行提取
            first_line = english_review.split('\n')[0]
            if first_line.startswith('# Literature Review:'):
                topic = first_line.replace('# Literature Review:', '').strip()
            else:
                topic = "学术文献综述"

    print(f"\n📖 研究主题: {topic}")

    # 确认翻译
    print(f"\n⚠️  注意: 翻译长文本可能需要2-5分钟")
    confirm = input("开始翻译? (y/n): ").strip().lower()
    if confirm != 'y':
        print("已取消")
        return

    # 翻译
    print("\n🔄 正在翻译，请稍候...")
    try:
        agent = TranslateAgent(settings.DEEPSEEK_API_KEY)
        chinese_review = await agent.translate_review(english_review, topic)

        # 保存
        output_path = file_path.replace('_EN_', '_ZH_')
        if output_path == file_path:
            # 如果没找到 _EN_，就在原文件名后加 _ZH
            base, ext = os.path.splitext(file_path)
            output_path = f"{base}_ZH{ext}"

        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(f"# 文献综述：{topic}\n\n")
            f.write(f"**翻译时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"**原文**: {os.path.basename(file_path)}\n\n")
            f.write("---\n\n")
            f.write(chinese_review)

        print(f"\n✅ 翻译完成！")
        print(f"📄 中文版保存至: {output_path}")

        # 显示预览
        print("\n📖 中文预览 (前300字符):")
        print("-" * 50)
        print(chinese_review[:300] + "...")
        print("-" * 50)

    except Exception as e:
        print(f"❌ 翻译失败: {e}")
        import traceback
        traceback.print_exc()


async def batch_translate():
    """批量翻译所有英文综述"""

    print("=" * 70)
    print("📝 批量翻译工具")
    print("   翻译 output 目录下所有英文综述")
    print("=" * 70)

    output_dir = "output"
    if not os.path.exists(output_dir):
        print(f"❌ 目录不存在: {output_dir}")
        return

    files = glob.glob(f"{output_dir}/review_*_EN_*.md")
    if not files:
        print(f"❌ 在 {output_dir} 目录下未找到英文综述文件")
        return

    print(f"\n📂 找到 {len(files)} 个英文综述文件:")
    for i, f in enumerate(files, 1):
        mtime = os.path.getmtime(f)
        date_str = datetime.fromtimestamp(mtime).strftime("%Y-%m-%d %H:%M")
        print(f"  {i}. {os.path.basename(f)} ({date_str})")

    confirm = input(f"\n是否翻译全部 {len(files)} 个文件? (y/n): ").strip().lower()
    if confirm != 'y':
        print("已取消")
        return

    agent = TranslateAgent(settings.DEEPSEEK_API_KEY)

    for i, file_path in enumerate(files, 1):
        print(f"\n{'=' * 50}")
        print(f"翻译 {i}/{len(files)}: {os.path.basename(file_path)}")

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                english_review = f.read()

            # 提取主题
            filename = os.path.basename(file_path)
            topic = "_".join(filename.split("_")[1:-2])
            if not topic:
                topic = "学术文献综述"

            chinese_review = await agent.translate_review(english_review, topic)

            output_path = file_path.replace('_EN_', '_ZH_')
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(f"# 文献综述：{topic}\n\n")
                f.write(f"**翻译时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
                f.write("---\n\n")
                f.write(chinese_review)

            print(f"✅ 翻译完成: {os.path.basename(output_path)}")

        except Exception as e:
            print(f"❌ 翻译失败: {e}")

        # 避免请求过快
        await asyncio.sleep(2)

    print(f"\n✅ 批量翻译完成！")


async def main():
    """主函数"""
    print("=" * 70)
    print("📝 文献综述翻译工具")
    print("   基于 DeepSeek API")
    print("=" * 70)

    # 检查API Key
    if not settings.DEEPSEEK_API_KEY:
        print("\n❌ 请设置 DEEPSEEK_API_KEY 环境变量")
        print("   在项目根目录创建 .env 文件，内容:")
        print("   DEEPSEEK_API_KEY=your_api_key_here")
        return

    print("\n请选择模式:")
    print("1. 翻译单个文件")
    print("2. 批量翻译所有英文综述")
    print("3. 退出")

    choice = input("\n请输入 (1-3): ").strip()

    if choice == '1':
        await translate_existing_review()
    elif choice == '2':
        await batch_translate()
    else:
        print("👋 再见！")


if __name__ == "__main__":
    asyncio.run(main())