"""
自定义 Markdown 扩展，支持图片属性语法
支持语法：![alt](url){: width=240px}
"""
import re
from markdown import Extension
from markdown.inlinepatterns import ImageInlineProcessor, IMAGE_LINK_RE


class ImageWidthProcessor(ImageInlineProcessor):
    """处理带宽度属性的图片"""

    def handleMatch(self, m, data):
        # 先调用父类处理图片
        node, start, end = super().handleMatch(m, data)
        
        if node is None:
            return node, start, end
        
        # 检查图片后面是否有 {: 属性} 语法
        # 查找从 end 开始的位置
        remaining_data = data[end:]
        
        # 匹配 {: width=...} 或 {: height=...} 或 {: class=...} 等属性
        attr_pattern = r'\s*\{\s*:\s*([^}]+)\s*\}'
        attr_match = re.match(attr_pattern, remaining_data)
        
        if attr_match:
            # 提取属性字符串
            attrs_str = attr_match.group(1)
            
            # 收集所有样式属性
            style_parts = []
            
            # 解析属性
            # 支持格式：width=240px, height=300px, class=my-class 等
            # 改进：允许属性值中包含引号
            attr_pairs = re.findall(r'(\w+)=(["\']?)([^\s\'"]+)(\2)', attrs_str)
            
            for attr_name, quote, attr_value, _ in attr_pairs:
                # 移除属性值中的引号
                attr_value = attr_value.strip('"\'')
                
                if attr_name == 'width':
                    # 使用 style 属性并添加 !important 确保优先级
                    style_parts.append(f'width: {attr_value} !important')
                elif attr_name == 'height':
                    style_parts.append(f'height: {attr_value} !important')
                elif attr_name == 'class':
                    node.set('class', attr_value)
                elif attr_name == 'id':
                    node.set('id', attr_value)
                elif attr_name == 'style':
                    # 合并用户提供的 style
                    style_parts.append(attr_value)
            
            # 如果有样式属性，设置到 node 上
            if style_parts:
                existing_style = node.get('style', '')
                if existing_style:
                    # 合并现有的样式
                    all_styles = existing_style.rstrip(';') + ';' + ';'.join(style_parts)
                else:
                    all_styles = ';'.join(style_parts)
                node.set('style', all_styles)
            
            # 更新 end 位置，跳过属性部分
            end = end + attr_match.end()
        
        return node, start, end


class ImageWidthExtension(Extension):
    """图片宽度扩展"""

    def extendMarkdown(self, md):
        # 直接注册自定义的图片处理器，使用更高的优先级
        # 这会覆盖默认的图片处理器
        md.inlinePatterns.register(ImageWidthProcessor(IMAGE_LINK_RE, md), 'image', 175)


def makeExtension(**kwargs):
    """创建扩展实例"""
    return ImageWidthExtension(**kwargs)
