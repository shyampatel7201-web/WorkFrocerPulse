import { toPng } from 'html-to-image'

export async function exportElementAsPng(elementId: string, filename: string): Promise<void> {
  const node = document.getElementById(elementId)
  if (!node) throw new Error(`Export target #${elementId} not found`)

  const dataUrl = await toPng(node, {
    pixelRatio: 2,
    backgroundColor: getComputedStyle(node).backgroundColor || '#ffffff',
  })

  const link = document.createElement('a')
  link.download = filename
  link.href = dataUrl
  link.click()
}