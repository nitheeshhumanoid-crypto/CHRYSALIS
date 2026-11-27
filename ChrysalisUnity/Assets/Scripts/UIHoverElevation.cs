using System.Collections;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

/// <summary>
/// =========================================================================
/// CHRYSALIS UI: Tactile Hover Elevation Controller
/// =========================================================================
/// Smoothly scales the UI glass panel and extends drop-shadow offset
/// upon cursor hover to simulate tactile physical elevation in 2.5D space.
/// </summary>
[RequireComponent(typeof(RectTransform))]
public class UIHoverElevation : MonoBehaviour, IPointerEnterHandler, IPointerExitHandler
{
    [Header("Scale Elevation Settings")]
    [Tooltip("Target scale when hovered (1.02x elevation)")]
    [SerializeField] private Vector3 hoverScale = new Vector3(1.02f, 1.02f, 1.02f);
    [Tooltip("Duration of the smooth elevation transition in seconds")]
    [SerializeField] private float transitionDuration = 0.15f;

    [Header("Shadow Lift Settings (Optional)")]
    [Tooltip("Reference to the panel's Shadow or Outline component")]
    [SerializeField] private Shadow dropShadow;
    [Tooltip("Shadow distance at rest")]
    [SerializeField] private Vector2 normalShadowDistance = new Vector2(0f, -2f);
    [Tooltip("Shadow distance when elevated (increased distance creates depth)")]
    [SerializeField] private Vector2 elevatedShadowDistance = new Vector2(0f, -8f);

    private RectTransform rectTransform;
    private Vector3 initialScale;
    private Coroutine transitionCoroutine;

    void Awake()
    {
        rectTransform = GetComponent<RectTransform>();
        initialScale = rectTransform.localScale;

        if (dropShadow == null)
        {
            dropShadow = GetComponent<Shadow>();
        }

        if (dropShadow != null)
        {
            normalShadowDistance = dropShadow.effectDistance;
        }
    }

    void OnDisable()
    {
        if (transitionCoroutine != null)
        {
            StopCoroutine(transitionCoroutine);
            transitionCoroutine = null;
        }
        if (rectTransform != null)
        {
            rectTransform.localScale = initialScale;
        }
        if (dropShadow != null)
        {
            dropShadow.effectDistance = normalShadowDistance;
        }
    }

    public void OnPointerEnter(PointerEventData eventData)
    {
        if (transitionCoroutine != null) StopCoroutine(transitionCoroutine);
        transitionCoroutine = StartCoroutine(AnimateElevation(hoverScale, elevatedShadowDistance));
    }

    public void OnPointerExit(PointerEventData eventData)
    {
        if (transitionCoroutine != null) StopCoroutine(transitionCoroutine);
        transitionCoroutine = StartCoroutine(AnimateElevation(initialScale, normalShadowDistance));
    }

    private IEnumerator AnimateElevation(Vector3 targetScale, Vector2 targetShadow)
    {
        Vector3 startScale = rectTransform.localScale;
        Vector2 startShadow = dropShadow != null ? dropShadow.effectDistance : normalShadowDistance;
        float elapsed = 0f;

        while (elapsed < transitionDuration)
        {
            elapsed += Time.unscaledDeltaTime;
            float t = Mathf.Clamp01(elapsed / transitionDuration);
            // Smooth ease-out cubic curve
            float smoothT = 1f - Mathf.Pow(1f - t, 3f);

            rectTransform.localScale = Vector3.LerpUnclamped(startScale, targetScale, smoothT);

            if (dropShadow != null)
            {
                dropShadow.effectDistance = Vector2.LerpUnclamped(startShadow, targetShadow, smoothT);
            }

            yield return null;
        }

        rectTransform.localScale = targetScale;
        if (dropShadow != null)
        {
            dropShadow.effectDistance = targetShadow;
        }
        transitionCoroutine = null;
    }
}
