# encoding: utf-8
# author: gemini-2.5-flash
# python version: 3.12.8

import os
import argparse
import sys

def get_markdown_heading_level(base_path, current_path):
	"""
	根据当前路径相对于基础路径的深度，计算Markdown标题级别。
	"""
	try:
		relative_path = os.path.relpath(current_path, base_path)
		if relative_path == ".":
			# 基础目录本身，使用二级标题
			return 2
		# 计算相对路径的深度，每个路径分隔符代表一层
		depth = len(relative_path.split(os.sep))
		# 基础目录是#1，直接子目录是#2，子子目录是#3，所以加2
		# min(6, ...) 是为了防止标题级别过高 (Markdown 通常支持 H1-H6)
		return min(6, 2 + depth)
	except ValueError:
		# 如果current_path不在base_path下，这通常不应该发生，但以防万一
		return 2

def get_language_hint(extension):
	"""
	根据文件扩展名返回Markdown代码块的语言提示。
	"""
	# 常用语言映射，可以根据需要添加更多
	language_map = {
		'.m': 'matlab',
		'.py': 'python',
		'.java': 'java',
		'.cpp': 'cpp',
		'.c': 'c',
		'.h': 'c',
		'.sh': 'bash',
		'.js': 'javascript',
		'.ts': 'typescript',
		'.html': 'html',
		'.css': 'css',
		'.json': 'json',
		'.xml': 'xml',
		'.md': 'markdown',
		'.txt': '', # 文本文件不指定语言
		'.yml': 'yaml',
		'.yaml': 'yaml',
		'.lua': 'lua',
		'.php': 'php',
		'.go': 'go',
		'.rb': 'ruby',
		'.rs': 'rust',
		'.swift': 'swift',
		'.sql': 'sql',
		'.kts': 'kotlin',
		'.ps1': 'powershell',
		'.bat': 'batch'
	}
	return language_map.get(extension.lower(), '') # 默认不指定语言

def merge_folder_to_markdown(folder_path, extensions, output_filename="project_summary.md"):
	"""
	读取指定文件夹中满足条件的文件，并将文件夹结构与文件内容合并到Markdown文件中。

	Args:
		folder_path (str): 要读取的根文件夹路径。
		extensions (list): 目标文件扩展名列表（如 ['.m', '.py']）。
		output_filename (str): 输出的Markdown文件名。
	"""
	if not os.path.isdir(folder_path):
		print(f"错误: 文件夹 '{folder_path}' 不存在或不是一个有效的目录。", file=sys.stderr)
		sys.exit(1)

	# 规范化文件夹路径，移除末尾斜杠，以便正确获取 basename
	normalized_folder_path = os.path.abspath(folder_path).rstrip(os.sep)
	project_name = os.path.basename(normalized_folder_path)

	markdown_lines = []
	markdown_lines.append(f"# 项目概览: {project_name}\n")
	markdown_lines.append(f"此文档整合了目录 `{normalized_folder_path}` 中，")
	markdown_lines.append(f"扩展名为 `{', '.join(extensions)}` 的文件结构与内容。\n\n")

	print(f"正在分析目录: {normalized_folder_path}")
	print(f"目标文件扩展名: {', '.join(extensions)}")
	print(f"输出文件: {output_filename}\n")

	# 存储所有目录和文件，用于构建树形结构（可选，如果需要更美观的目录树）
	# 这里我们直接遍历并写入，保证顺序
	
	# 遍历所有文件和目录
	for root, dirs, files in os.walk(normalized_folder_path):
		# 忽略隐藏目录，可以根据需要修改
		dirs[:] = [d for d in dirs if not d.startswith('.')]
		
		# 获取当前目录相对于根目录的路径
		relative_path_display = os.path.relpath(root, normalized_folder_path)
		if relative_path_display == ".":
			relative_path_display = project_name # 根目录显示项目名
			
		heading_level = get_markdown_heading_level(normalized_folder_path, root)
		
		# 添加文件夹标题
		markdown_lines.append(f"{'#' * heading_level} 目录: `{relative_path_display}`\n")
		
		# 查找并添加文件内容
		found_files_in_dir = []
		for file_name in sorted(files): # 按字母顺序排序文件，确保输出一致性
			file_extension = os.path.splitext(file_name)[1].lower()
			if file_extension in extensions:
				found_files_in_dir.append(file_name)

		if not found_files_in_dir:
			markdown_lines.append(f"该目录中没有找到指定扩展名的文件。\n")
		else:
			for file_name in found_files_in_dir:
				full_file_path = os.path.join(root, file_name)
				relative_file_path = os.path.relpath(full_file_path, normalized_folder_path)
				
				# 文件标题比目录标题高一级
				file_heading_level = min(6, heading_level + 1)
				markdown_lines.append(f"\n{'#' * file_heading_level} 文件: `{relative_file_path}`\n")
				markdown_lines.append("---\n") # 分隔线

				try:
					with open(full_file_path, 'r', encoding='utf-8') as f:
						file_content = f.read()
						language_hint = get_language_hint(file_extension)
						markdown_lines.append(f"```{language_hint}\n")
						markdown_lines.append(file_content.strip()) # 移除首尾空白，更整洁
						markdown_lines.append("\n```\n")
				except UnicodeDecodeError:
					markdown_lines.append(
						f"```text\n"
						f"# 错误: 无法使用 UTF-8 编码读取文件 '{file_name}'。可能存在编码问题。\n"
						f"# 已跳过该文件内容。\n"
						f"```\n"
					)
				except Exception as e:
					markdown_lines.append(
						f"```text\n"
						f"# 错误: 读取文件 '{file_name}' 时发生意外错误: {e}\n"
						f"# 已跳过该文件内容。\n"
						f"```\n"
					)
			markdown_lines.append("\n") # 确保文件之间有空行

	try:
		with open(output_filename, 'w', encoding='utf-8') as outfile:
			outfile.write("\n".join(markdown_lines))
		print(f"\n成功生成 Markdown 文件: {output_filename}")
	except IOError as e:
		print(f"错误: 无法写入输出文件 '{output_filename}': {e}", file=sys.stderr)
		sys.exit(1)

def main():
	parser = argparse.ArgumentParser(
		description="将指定文件夹中的文件内容和结构合并到Markdown文件中。",
		formatter_class=argparse.RawTextHelpFormatter
	)
	parser.add_argument(
		"folder_path",
		help="要读取的根文件夹路径。"
	)
	parser.add_argument(
		"-e", "--extensions",
		nargs='+', # 允许一个或多个扩展名
		required=True,
		help="指定要包含的文件扩展名列表，例如: .m .py .txt。请包含点号(.)。"
	)
	parser.add_argument(
		"-o", "--output",
		default="project_summary.md",
		help="输出的Markdown文件名 (默认: project_summary.md)。"
	)

	args = parser.parse_args()

	# 规范化扩展名，确保都以点开头且小写
	clean_extensions = [ext.lower() if ext.startswith('.') else '.' + ext.lower() for ext in args.extensions]

	merge_folder_to_markdown(args.folder_path, clean_extensions, args.output)

if __name__ == "__main__":
	main()
