# from datasets import load_dataset

# # 1. 指定数据集的名称 (例如下载 imdb 影评数据集)
# dataset_name = "Salesforce/LiveResearchBench" 

# # 2. 下载并加载数据集
# # 这会自动将数据下载到本地的默认缓存目录 (~/.cache/huggingface/datasets)
# print(f"正在下载数据集: {dataset_name}...")
# dataset = load_dataset(dataset_name, "question_only", token="")

# print("下载完成！数据集结构如下：")
# print(dataset)

# # 3. (可选) 将数据集保存到你指定的本地目录
# local_save_path = "/home/zrb/deep-research/benchmarks/LiveResearchBench/data"
# dataset.save_to_disk(local_save_path)
# print(f"数据集已保存至本地目录: {local_save_path}")

from datasets import Dataset

# 你的 .arrow 文件路径
file_path = "/home/zrb/deep-research/benchmarks/LiveResearchBench/data/test/data-00000-of-00001.arrow"

# 从本地文件加载
dataset = Dataset.from_file(file_path)

# 1. 查看数据集的整体结构（包含哪些列，有多少条数据）
print("=== 数据集结构 ===")
print(dataset)

# 2. 打印第一条数据看看具体内容
print("\n=== 第一条数据内容 ===")
print(dataset[0])

print(len(dataset))