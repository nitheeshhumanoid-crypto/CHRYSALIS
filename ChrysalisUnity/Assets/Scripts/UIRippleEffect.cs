using System.Collections;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

/// <summary>
/// =========================================================================
/// CHRYSALIS UI: Tactile Click Ripple Effect Controller
/// =========================================================================
/// On click (IPointerDownHandler), instantiates a radial expanding ripple 
/// at the pointer's exact local coordinates, scales up smoothly, fades alpha 
/// to 0 over 0.3s, and cleans up. Works with RectMask2D to clip inside cards.
/// =========================================================================
/// </summary>
[RequireComponent(typeof(RectTransform))]
public class UIRippleEffect : MonoBehaviour, IPointerDownHandler
{
    [Header("Ripple Configuration")]
    [Tooltip("Optional custom ripple circle prefab. If left null, a procedural circle is generated.")]
    [SerializeField] private GameObject ripplePrefab;

    [Tooltip("Base color of the expanding ripple pulse")]
    [SerializeField] private Color rippleColor = new Color(1f, 1f, 1f, 0.35f);

    [Tooltip("Total duration of the ripple expansion and fade out")]
    [SerializeField] private float rippleDuration = 0.30f;

    [Tooltip("Final pixel diameter of the ripple circle")]
    [SerializeField] private float maxRippleSize = 350f;

    private RectTransform panelRectTransform;

    void Awake()
    {
        panelRectTransform = GetComponent<RectTransform>();
    }

    public void OnPointerDown(PointerEventData eventData)
    {
        // 1. Convert screen touch/mouse coordinates into panel local coordinates
        if (!RectTransformUtility.ScreenPointToLocalPointInRectangle(
            panelRectTransform,
            eventData.position,
            eventData.pressEventCamera,
            out Vector2 localPoint))
        {
            return;
        }

        // 2. Instantiate or spawn the ripple element
        GameObject rippleObj;
        RectTransform rippleRect;
        CanvasRenderer canvasRenderer;
        Image rippleImg;

        if (ripplePrefab != null)
        {
            rippleObj = Instantiate(ripplePrefab, transform);
            rippleRect = rippleObj.GetComponent<RectTransform>();
            canvasRenderer = rippleObj.GetComponent<CanvasRenderer>();
            rippleImg = rippleObj.GetComponent<Image>();
        }
        else
        {
            // Procedural fallback if no prefab is assigned
            rippleObj = new GameObject("Tactile_Ripple", typeof(RectTransform), typeof(CanvasRenderer), typeof(Image));
            rippleObj.transform.SetParent(transform, false);
            rippleRect = rippleObj.GetComponent<RectTransform>();
            canvasRenderer = rippleObj.GetComponent<CanvasRenderer>();
            rippleImg = rippleObj.GetComponent<Image>();

            // Procedural soft circular sprite
            rippleImg.sprite = GetOrCreateCircleSprite();
        }

        // 3. Ensure ripple does not intercept mouse clicks or raycasts
        if (rippleImg != null)
        {
            rippleImg.raycastTarget = false;
            rippleImg.color = rippleColor;
        }

        // 4. Anchor and position at click point
        rippleRect.anchorMin = new Vector2(0.5f, 0.5f);
        rippleRect.anchorMax = new Vector2(0.5f, 0.5f);
        rippleRect.pivot = new Vector2(0.5f, 0.5f);
        rippleRect.anchoredPosition = localPoint;
        rippleRect.sizeDelta = new Vector2(maxRippleSize, maxRippleSize);
        rippleRect.localScale = Vector3.zero;

        // 5. Run expansion and fade-out coroutine
        StartCoroutine(AnimateRipple(rippleObj, rippleRect, canvasRenderer));
    }

    private IEnumerator AnimateRipple(GameObject rippleObj, RectTransform rippleRect, CanvasRenderer renderer)
    {
        float elapsed = 0f;
        float startAlpha = rippleColor.a;

        if (renderer != null)
        {
            renderer.SetAlpha(startAlpha);
        }

        while (elapsed < rippleDuration)
        {
            elapsed += Time.unscaledDeltaTime;
            float t = Mathf.Clamp01(elapsed / rippleDuration);

            // Ease-out quad for natural fluid expansion
            float scaleT = 1f - (1f - t) * (1f - t);
            rippleRect.localScale = Vector3.LerpUnclamped(Vector3.zero, Vector3.one, scaleT);

            // Linear fade out to 0 alpha
            float currentAlpha = Mathf.Lerp(startAlpha, 0f, t);
            if (renderer != null)
            {
                renderer.SetAlpha(currentAlpha);
            }

            yield return null;
        }

        Destroy(rippleObj);
    }

    private static Sprite circleSpriteCache = null;
    private static Sprite GetOrCreateCircleSprite()
    {
        if (circleSpriteCache != null) return circleSpriteCache;

        const int size = 128;
        Texture2D tex = new Texture2D(size, size, TextureFormat.RGBA32, false);
        tex.wrapMode = TextureWrapMode.Clamp;
        tex.filterMode = FilterMode.Bilinear;

        Vector2 center = new Vector2(size * 0.5f, size * 0.5f);
        float radius = size * 0.48f;

        Color[] pixels = new Color[size * size];
        for (int y = 0; y < size; y++)
        {
            for (int x = 0; x < size; x++)
            {
                float dist = Vector2.Distance(new Vector2(x, y), center);
                float alpha = Mathf.Clamp01((radius - dist) / 1.5f);
                pixels[y * size + x] = new Color(1f, 1f, 1f, alpha);
            }
        }

        tex.SetPixels(pixels);
        tex.Apply();
        circleSpriteCache = Sprite.Create(tex, new Rect(0, 0, size, size), new Vector2(0.5f, 0.5f));
        return circleSpriteCache;
    }
}
