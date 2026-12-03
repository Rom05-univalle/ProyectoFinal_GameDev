using UnityEngine;
using UnityEngine.UI;

namespace LineaDeRuptura.UI
{
    public sealed class CriticalHealthEdges : MaskableGraphic
    {
        protected override void OnPopulateMesh(VertexHelper mesh)
        {
            mesh.Clear();
            Rect rect = GetPixelAdjustedRect();
            Vector2 center = rect.center;
            Vector2 extent = rect.size * 0.5f;
            Color32 outer = color;
            Color32 inner = outer;
            inner.a = 0;
            const int segments = 48;
            for (int i = 0; i <= segments; i++)
            {
                float angle = i * Mathf.PI * 2f / segments;
                var dir = new Vector2(Mathf.Cos(angle), Mathf.Sin(angle));
                var edge = dir / Mathf.Max(Mathf.Abs(dir.x), Mathf.Abs(dir.y));
                mesh.AddVert(center + Vector2.Scale(edge, extent), outer, Vector2.zero);
                mesh.AddVert(center + Vector2.Scale(dir * .83f, extent), inner, Vector2.zero);
                if (i == 0) continue;
                int end = i * 2;
                mesh.AddTriangle(end - 2, end - 1, end);
                mesh.AddTriangle(end, end - 1, end + 1);
            }
        }
    }
}
