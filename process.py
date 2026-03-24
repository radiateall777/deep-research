from pathlib import Path

# 指定你的目标目录
target_dir = Path("/home/zrb/deep-research/benchmarks/liveresearchbench/results/edr_reports_qwen3-max")

# 确保目录存在
if not target_dir.exists():
    print(f"目录不存在，请检查路径: {target_dir}")
else:
    count = 0
    # 遍历目录下所有的 .md 文件
    for filepath in target_dir.glob("*.md"):
        # 防呆设计：如果文件已经是以 qid_ 开头，说明改过了，直接跳过
        if filepath.name.startswith("qid_"):
            continue
            
        # filepath.stem 会获取不带后缀的文件名，比如：infoco2F10Hm9IIrzZsKJR
        original_name = filepath.stem 
        
        # 拼接新的文件名
        new_filename = f"qid_{original_name}_report.md"
        new_filepath = target_dir / new_filename
        
        # 执行重命名
        filepath.rename(new_filepath)
        print(f"已重命名: {filepath.name}  ->  {new_filename}")
        count += 1
        
    print(f"\n🎉 搞定！共重命名了 {count} 个文件。")