using UnityEngine;
using UnityEditor;
using TMPro;

public static class FixTMPLayout
{
    [MenuItem("Chrysalis/Fix TMP Inputs")]
    public static void ForceFixTMPInputs()
    {
        var inputFields = Object.FindObjectsByType<TMP_InputField>(FindObjectsInactive.Include, FindObjectsSortMode.None);
        int modifiedCount = 0;

        foreach (var input in inputFields)
        {
            Undo.RecordObject(input, "Force Fix TMP Inputs");

            // 1. Text Area Viewport Padding (RectTransform)
            if (input.textViewport != null)
            {
                Undo.RecordObject(input.textViewport, "Adjust Viewport Padding");
                input.textViewport.anchorMin = Vector2.zero;
                input.textViewport.anchorMax = Vector2.one;
                input.textViewport.offsetMin = new Vector2(15f, 2f);
                input.textViewport.offsetMax = new Vector2(-15f, -2f);
                EditorUtility.SetDirty(input.textViewport);
            }

            // 2. Main Text (TMP) Component
            if (input.textComponent != null)
            {
                Undo.RecordObject(input.textComponent, "Force Text TMP Formatting");
                input.textComponent.enableAutoSizing = false;
                input.textComponent.fontSize = 16f;
                input.textComponent.alignment = TextAlignmentOptions.MidlineLeft;
                input.textComponent.margin = new Vector4(15f, 0f, 15f, 0f);
                input.textComponent.overflowMode = TextOverflowModes.Ellipsis;
                EditorUtility.SetDirty(input.textComponent);
            }

            // 3. Placeholder Text (TMP) Component
            if (input.placeholder is TextMeshProUGUI placeholderTMP)
            {
                Undo.RecordObject(placeholderTMP, "Force Placeholder TMP Formatting");
                placeholderTMP.enableAutoSizing = false;
                placeholderTMP.fontSize = 16f;
                placeholderTMP.alignment = TextAlignmentOptions.MidlineLeft;
                placeholderTMP.margin = new Vector4(15f, 0f, 15f, 0f);
                placeholderTMP.overflowMode = TextOverflowModes.Ellipsis;
                EditorUtility.SetDirty(placeholderTMP);
            }

            EditorUtility.SetDirty(input);
            modifiedCount++;
        }

        Debug.Log($"[Chrysalis] SUCCESS: Hardcoded TMP formatting (16pt, Margin: 15px, MidlineLeft, Ellipsis) applied to {modifiedCount} Input Fields!");
    }
}