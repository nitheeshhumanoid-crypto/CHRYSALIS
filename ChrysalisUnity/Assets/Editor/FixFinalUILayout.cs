// ============================================================================
// FixFinalUILayout.cs
// Place this file inside:  Assets/Editor/FixFinalUILayout.cs
//
// Usage: Unity top menu → Chrysalis → Fix Final Layout
//
// Fixes:
//   1. Top-right box (RecalibrateBox / ActiveStatusBox) getting clipped
//   2. Top-left logo + title text squished / messy
// ============================================================================

#if UNITY_EDITOR
using UnityEditor;
using UnityEngine;
using UnityEngine.UI;
using TMPro;

public static class FixFinalUILayout
{
    // -------------------------------------------------------------------------
    // Candidate names to search for each logical UI group.
    // The script tries each name in order and uses the first match found.
    // Add your own names here if the hierarchy differs.
    // -------------------------------------------------------------------------

    private static readonly string[] TopRightCandidates =
    {
        "RecalibrateBox",
        "ActiveStatusBox",
        "TopRightBox",
        "HeaderRight",
        "header-right",
        "ControlsBox",
        "RightControls",
        "TopRightPanel",
        "ButtonBox",
        "StatusBox"
    };

    private static readonly string[] TopLeftContainerCandidates =
    {
        "HeaderLeft",
        "LogoTitleGroup",
        "TopLeftBox",
        "header-left",
        "LogoContainer",
        "TitleContainer",
        "BrandContainer",
        "TopLeft",
        "LogoGroup"
    };

    private static readonly string[] LogoImageCandidates =
    {
        "ChrysalisLogo",
        "Logo",
        "LogoImage",
        "chrysalis-logo-img",
        "BrandLogo",
        "AppLogo",
        "Icon"
    };

    private static readonly string[] TitleTextCandidates =
    {
        "ChrysalisTitle",
        "TitleText",
        "AppTitle",
        "LogoText",
        "HeaderTitle",
        "BrandTitle",
        "ChrysalisLabel",
        "TitleLabel"
    };

    // =========================================================================
    [MenuItem("Chrysalis/Fix Final Layout")]
    // =========================================================================
    public static void FixLayout()
    {
        int fixCount = 0;
        string report = "";

        // ----- FIX 1: Top-Right Box ------------------------------------------
        GameObject topRight = FindByNames(TopRightCandidates);
        if (topRight != null)
        {
            RectTransform rt = topRight.GetComponent<RectTransform>();
            if (rt != null)
            {
                Undo.RecordObject(rt, "Fix Top-Right Anchors");

                // Anchor and pivot to Top-Right corner
                rt.anchorMin        = new Vector2(1f, 1f);
                rt.anchorMax        = new Vector2(1f, 1f);
                rt.pivot            = new Vector2(1f, 1f);

                // 20px inset from top-right edge (negative = move left & down)
                rt.anchoredPosition = new Vector2(-20f, -20f);

                EditorUtility.SetDirty(rt);
                report += $"✅  Top-Right fixed → '{topRight.name}'\n" +
                           "     anchorMin/Max=(1,1), pivot=(1,1), pos=(-20,-20)\n\n";
                fixCount++;
            }
        }
        else
        {
            report += $"⚠️  Top-Right container NOT FOUND.\n" +
                       $"     Searched: {string.Join(", ", TopRightCandidates)}\n" +
                       $"     ➡ Rename your GameObject to one of the above, then re-run.\n\n";
        }

        // ----- FIX 2a: Top-Left Container – HorizontalLayoutGroup ------------
        GameObject topLeft = FindByNames(TopLeftContainerCandidates);
        if (topLeft != null)
        {
            Undo.RecordObject(topLeft, "Fix Top-Left HLG");

            HorizontalLayoutGroup hlg = topLeft.GetComponent<HorizontalLayoutGroup>();
            if (hlg == null)
            {
                hlg = Undo.AddComponent<HorizontalLayoutGroup>(topLeft);
                report += $"   ➕ Added HorizontalLayoutGroup to '{topLeft.name}'\n";
            }

            hlg.childAlignment    = TextAnchor.MiddleLeft;
            hlg.childControlWidth = true;
            hlg.childControlHeight= false;
            hlg.spacing           = 10f;
            hlg.padding           = new RectOffset(8, 8, 0, 0);

            EditorUtility.SetDirty(topLeft);
            report += $"✅  Top-Left HLG fixed → '{topLeft.name}'\n" +
                       "     childAlignment=MiddleLeft, childControlWidth=true\n\n";
            fixCount++;

            // ----- FIX 2b: Logo Image – LayoutElement ------------------------
            GameObject logoGO = FindChildByNames(topLeft.transform, LogoImageCandidates);
            if (logoGO != null)
            {
                Undo.RecordObject(logoGO, "Fix Logo LayoutElement");

                LayoutElement le = logoGO.GetComponent<LayoutElement>();
                if (le == null)
                {
                    le = Undo.AddComponent<LayoutElement>(logoGO);
                    report += $"   ➕ Added LayoutElement to '{logoGO.name}'\n";
                }

                le.minWidth    = 60f;
                le.minHeight   = 60f;
                le.preferredWidth  = 60f;
                le.preferredHeight = 60f;

                EditorUtility.SetDirty(logoGO);
                report += $"✅  Logo LayoutElement set → '{logoGO.name}'\n" +
                           "     minWidth=60, minHeight=60\n\n";
                fixCount++;
            }
            else
            {
                report += $"⚠️  Logo Image child NOT FOUND under '{topLeft.name}'.\n" +
                           $"     Searched: {string.Join(", ", LogoImageCandidates)}\n\n";
            }

            // ----- FIX 2c: Title TextMeshProUGUI -----------------------------
            GameObject titleGO = FindChildByNames(topLeft.transform, TitleTextCandidates);

            // Also try searching the whole scene if not found under topLeft
            if (titleGO == null)
                titleGO = FindByNames(TitleTextCandidates);

            if (titleGO != null)
            {
                TextMeshProUGUI tmp = titleGO.GetComponent<TextMeshProUGUI>();
                if (tmp == null)
                    tmp = titleGO.GetComponentInChildren<TextMeshProUGUI>();

                if (tmp != null)
                {
                    Undo.RecordObject(tmp, "Fix Title TMP");

                    tmp.enableAutoSizing = false;
                    tmp.fontSize         = 24f;
                    tmp.alignment        = TextAlignmentOptions.MidlineLeft;
                    tmp.overflowMode     = TextOverflowModes.Ellipsis;

                    EditorUtility.SetDirty(tmp);
                    report += $"✅  Title TMP fixed → '{titleGO.name}'\n" +
                               "     autoSize=false, fontSize=24, align=MidlineLeft, overflow=Ellipsis\n\n";
                    fixCount++;
                }
                else
                {
                    report += $"⚠️  TextMeshProUGUI NOT FOUND on '{titleGO.name}' or its children.\n\n";
                }
            }
            else
            {
                report += $"⚠️  Title Text child NOT FOUND.\n" +
                           $"     Searched: {string.Join(", ", TitleTextCandidates)}\n\n";
            }
        }
        else
        {
            report += $"⚠️  Top-Left container NOT FOUND.\n" +
                       $"     Searched: {string.Join(", ", TopLeftContainerCandidates)}\n" +
                       $"     ➡ Rename your GameObject to one of the above, then re-run.\n\n";
        }

        // ----- Final Report --------------------------------------------------
        string header = $"Chrysalis // Fix Final Layout — {fixCount} fix(es) applied\n" +
                        new string('─', 55) + "\n\n";

        if (fixCount > 0)
        {
            // Mark the scene dirty so Unity prompts to save
            UnityEditor.SceneManagement.EditorSceneManager
                .MarkAllScenesDirty();
        }

        Debug.Log(header + report);
        EditorUtility.DisplayDialog(
            "Chrysalis // Fix Final Layout",
            header + report +
            (fixCount > 0 ? "\nSave the scene (Ctrl+S) to persist all changes." : ""),
            "OK");
    }

    // =========================================================================
    // Helpers
    // =========================================================================

    /// <summary>
    /// Searches the entire active scene hierarchy for a GameObject whose name
    /// matches any of the supplied candidates (case-insensitive contains check).
    /// Returns the first match, or null if none found.
    /// </summary>
    private static GameObject FindByNames(string[] candidates)
    {
        // FindObjectsByType is the non-deprecated API in Unity 2022+
        // Falls back gracefully on older versions via the pragma below.
#if UNITY_2022_2_OR_NEWER
        GameObject[] all = Object.FindObjectsByType<GameObject>(FindObjectsSortMode.None);
#else
        GameObject[] all = Object.FindObjectsOfType<GameObject>();
#endif
        foreach (string candidate in candidates)
        {
            string lower = candidate.ToLowerInvariant();
            foreach (GameObject go in all)
            {
                if (go.name.ToLowerInvariant().Contains(lower))
                    return go;
            }
        }
        return null;
    }

    /// <summary>
    /// Searches immediate and deep children of <paramref name="parent"/> for a
    /// GameObject whose name matches any of the supplied candidates.
    /// </summary>
    private static GameObject FindChildByNames(Transform parent, string[] candidates)
    {
        foreach (string candidate in candidates)
        {
            string lower = candidate.ToLowerInvariant();
            foreach (Transform child in parent.GetComponentsInChildren<Transform>(includeInactive: true))
            {
                if (child == parent) continue;
                if (child.name.ToLowerInvariant().Contains(lower))
                    return child.gameObject;
            }
        }
        return null;
    }
}
#endif
