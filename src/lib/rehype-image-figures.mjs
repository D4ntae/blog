/**
 * Turn Markdown images with titles into semantic figures.
 *
 * Markdown:
 *   ![Useful alt text](./image.webp "Visible caption")
 */
export default function rehypeImageFigures() {
  return (tree) => {
    visit(tree);
  };
}

function visit(node) {
  if (!node || !Array.isArray(node.children)) return;

  for (let index = 0; index < node.children.length; index += 1) {
    const child = node.children[index];
    const image = getOnlyImage(child);
    const caption = image?.properties?.title;

    if (image && typeof caption === 'string' && caption.trim()) {
      const properties = { ...image.properties };
      delete properties.title;

      node.children[index] = {
        type: 'element',
        tagName: 'figure',
        properties: { className: ['post-figure'] },
        children: [
          { ...image, properties },
          {
            type: 'element',
            tagName: 'figcaption',
            properties: {},
            children: [{ type: 'text', value: caption.trim() }],
          },
        ],
      };
      continue;
    }

    visit(child);
  }
}

function getOnlyImage(node) {
  if (!node || node.type !== 'element' || node.tagName !== 'p') return null;

  const meaningfulChildren = node.children.filter(
    (child) => child.type !== 'text' || child.value.trim() !== '',
  );

  if (meaningfulChildren.length !== 1) return null;

  const [child] = meaningfulChildren;
  return child.type === 'element' && child.tagName === 'img' ? child : null;
}
