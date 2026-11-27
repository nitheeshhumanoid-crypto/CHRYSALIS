using System.Collections;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;
using TMPro;

/// <summary>
/// =========================================================================
/// CHRYSALIS UI: TextMeshPro Input Field Focus State Controller
/// =========================================================================
/// Provides clinical tactile focus states for interactive patient parameters.
/// Automatically handles border color shifting, glowing outline activation,
/// and I-beam cursor styling upon selection and hover.
/// =========================================================================
/// </summary>
[RequireComponent(typeof(TMP_InputField))]
public class UIInputFieldFocusState : MonoBehaviour, ISelectHandler, IDeselectHandler, IPointerEnterHandler, IPointerExitHandler
{
    [Header("Border & Outline Targets")]
    [Tooltip("The border Image component around the input field (or null to auto-detect child/self)")]
    [SerializeField] private Graphic borderGraphic;

    [Tooltip("Optional Outline or Shadow component for extra glow depth")]
    [SerializeField] private Outline glowingOutline;

    [Header("Clinical Color Palette")]
    [Tooltip("Subtle 15% white border at rest")]
    [SerializeField] private Color normalBorderColor = new Color(1f, 1f, 1f, 0.15f);

    [Tooltip("Slightly elevated 30% white border on cursor hover")]
    [SerializeField] private Color hoverBorderColor = new Color(1f, 1f, 1f, 0.30f);

    [Tooltip("Vibrant clinical cyan glow when active/editing")]
    [SerializeField] private Color focusedBorderColor = new Color(0.02f, 0.71f, 0.83f, 0.90f); // #06B6D4

    [Tooltip("Outline glow color when focused")]
    [SerializeField] private Color focusedOutlineColor = new Color(0.02f, 0.71f, 0.83f, 0.45f);

    [Header("Transition Settings")]
    [SerializeField] private float transitionDuration = 0.15f;

    private TMP_InputField inputField;
    private bool isFocused = false;
    private bool isHovered = false;
    private Coroutine colorTransitionCoroutine;

    void Awake()
    {
        inputField = GetComponent<TMP_InputField>();

        // Auto-detect border graphic if not manually assigned
        if (borderGraphic == null)
        {
            borderGraphic = GetComponent<Image>();
            if (borderGraphic == null)
            {
                borderGraphic = GetComponentInChildren<Image>();
            }
        }

        if (glowingOutline == null)
        {
            glowingOutline = GetComponent<Outline>();
        }

        // Configure I-beam caret styling on the TMP_InputField
        if (inputField != null)
        {
            inputField.caretWidth = 2;
            inputField.customCaretColor = true;
            inputField.caretColor = Color.white;
            inputField.caretBlinkRate = 0.85f;
        }

        ApplyColorImmediate(normalBorderColor, Color.clear);
    }

    public void OnSelect(BaseEventData eventData)
    {
        isFocused = true;
        TransitionToColor(focusedBorderColor, focusedOutlineColor);
    }

    public void OnDeselect(BaseEventData eventData)
    {
        isFocused = false;
        Color targetBorder = isHovered ? hoverBorderColor : normalBorderColor;
        TransitionToColor(targetBorder, Color.clear);
    }

    public void OnPointerEnter(PointerEventData eventData)
    {
        isHovered = true;
        if (!isFocused)
        {
            TransitionToColor(hoverBorderColor, Color.clear);
        }
    }

    public void OnPointerExit(PointerEventData eventData)
    {
        isHovered = false;
        if (!isFocused)
        {
            TransitionToColor(normalBorderColor, Color.clear);
        }
    }

    private void TransitionToColor(Color targetBorder, Color targetOutline)
    {
        if (colorTransitionCoroutine != null) StopCoroutine(colorTransitionCoroutine);
        colorTransitionCoroutine = StartCoroutine(AnimateColorTransition(targetBorder, targetOutline));
    }

    private IEnumerator AnimateColorTransition(Color targetBorder, Color targetOutline)
    {
        Color startBorder = borderGraphic != null ? borderGraphic.color : normalBorderColor;
        Color startOutline = glowingOutline != null ? glowingOutline.effectColor : Color.clear;
        float elapsed = 0f;

        while (elapsed < transitionDuration)
        {
            elapsed += Time.unscaledDeltaTime;
            float t = Mathf.Clamp01(elapsed / transitionDuration);
            float smoothT = 1f - Mathf.Pow(1f - t, 3f); // Smooth ease-out cubic

            if (borderGraphic != null)
            {
                borderGraphic.color = Color.Lerp(startBorder, targetBorder, smoothT);
            }
            if (glowingOutline != null)
            {
                glowingOutline.effectColor = Color.Lerp(startOutline, targetOutline, smoothT);
            }

            yield return null;
        }

        ApplyColorImmediate(targetBorder, targetOutline);
        colorTransitionCoroutine = null;
    }

    private void ApplyColorImmediate(Color borderCol, Color outlineCol)
    {
        if (borderGraphic != null) borderGraphic.color = borderCol;
        if (glowingOutline != null) glowingOutline.effectColor = outlineCol;
    }
}
