using UnityEngine;
using UnityEditor;
using TMPro;
using UnityEngine.UI;

public static class FixTMPMargins
{
    [MenuItem("Chrysalis/Fix All TMP Input Margins & Formatting")]
    public static void FixAllInputs()
    {
        int count = 0;
        var allInputs = Object.FindObjectsByType<TMP_InputField>(FindObjectsInactive.Include, FindObjectsSortMode.None);

        foreach (var input in allInputs)
        {
            Undo.RecordObject(input, "Fix TMP Input Formatting");

            // 1. Text Area Padding / Inset adjustment
            if (input.textViewport != null)
            {
                Undo.RecordObject(input.textViewport, "Adjust Text Area Padding");
                input.textViewport.anchorMin = Vector2.zero;
                input.textViewport.anchorMax = Vector2.one;
                input.textViewport.offsetMin = new Vector2(14f, 2f);
                input.textViewport.offsetMax = new Vector2(-14f, -2f);
            }

            // 2. Fix Text (TMP) Component
            if (input.textComponent != null)
            {
                Undo.RecordObject(input.textComponent, "Configure Text TMP");
                input.textComponent.enableAutoSizing = false;
                input.textComponent.fontSize = 14f;
                input.textComponent.alignment = TextAlignmentOptions.MidlineLeft;
                input.textComponent.overflowMode = TextOverflowModes.Ellipsis;
                input.textComponent.margin = new Vector4(4f, 0f, 4f, 0f);
                EditorUtility.SetDirty(input.textComponent);
            }

            // 3. Fix Placeholder Component
            if (input.placeholder is TextMeshProUGUI placeholderTMP)
            {
                Undo.RecordObject(placeholderTMP, "Configure Placeholder TMP");
                placeholderTMP.enableAutoSizing = false;
                placeholderTMP.fontSize = 14f;
                placeholderTMP.alignment = TextAlignmentOptions.MidlineLeft;
                placeholderTMP.overflowMode = TextOverflowModes.Ellipsis;
                placeholderTMP.margin = new Vector4(4f, 0f, 4f, 0f);
                EditorUtility.SetDirty(placeholderTMP);
            }

            EditorUtility.SetDirty(input);
            count++;
        }

        Debug.Log($"[Chrysalis] SUCCESS: Standardized padding, auto-size, and overflow on {count} TMP Input Fields!");
    }
}