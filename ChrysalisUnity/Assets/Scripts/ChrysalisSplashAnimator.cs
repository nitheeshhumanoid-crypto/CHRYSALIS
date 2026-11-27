using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

/// <summary>
/// =========================================================================================================
/// CHRYSALIS SPLASH ANIMATOR & AUTONOMOUS GHOST CURSOR ENGINE
/// =========================================================================================================
/// Author: Senior Unity Technical Artist & UI/UX Specialist
/// Project: Chrysalis - Maternal-Fetal Pharmacokinetic (PK) Digital Twin
/// 
/// DESCRIPTION:
/// Hypnotic, atmospheric background visualizer and autonomous UI demonstrator.
/// Combines mathematical sinusoidal breathing, dual-tone HDR color shifts (Purple to Gold),
/// a DNA-helix background particle network, and a realistic human-like "Ghost" cursor
/// driven by cubic Bezier curves and Perlin noise to showcase hands-free interactive demos.
/// 
/// STEP-BY-STEP SETUP INSTRUCTIONS (UNITY EDITOR):
/// 1. ATTACH TO CANVAS:
///    - In your scene Hierarchy, select your main UI Canvas (or create one: GameObject -> UI -> Canvas).
///    - Ensure the Canvas Render Mode is set to 'Screen Space - Overlay' or 'Screen Space - Camera'.
///    - Add this component to the Canvas GameObject (Add Component -> ChrysalisSplashAnimator).
/// 
/// 2. ASSIGN LOGO IMAGE:
///    - In the Canvas, create a UI Image containing your Chrysalis logo.
///    - Drag the logo Image (or its RectTransform/CanvasGroup) into the 'Logo Image' field.
/// 
/// 3. CONFIGURE BACKGROUND PARTICLES:
///    - Create a Particle System in your scene (GameObject -> Effects -> Particle System).
///    - Drag it into the 'Background Placental Particles' field in the Inspector.
///    - *Note:* If left empty, the script automatically generates a procedural DNA-helix particle network.
/// 
/// 4. CONFIGURE GHOST CURSOR & INTERACTIVE TARGETS:
///    - Drag any UI Cards, Buttons, or Compartment Readouts into the 'Interactive Targets' array.
///    - The ghost cursor will automatically calculate natural Bezier patrol paths between them.
///    - Check 'Use Autonomous Simulation' for automatic exhibition/demo looping.
///    - Uncheck 'Use Autonomous Simulation' to give full mouse control back to the user with magnetic glow intact.
/// =========================================================================================================
/// </summary>
[DisallowMultipleComponent]
#pragma warning disable 0649
public class ChrysalisSplashAnimator : MonoBehaviour
{
    // =====================================================================================================
    // 1. INSPECTOR FIELDS & DESIGN SYSTEM CONFIGURATION
    // =====================================================================================================
    [Header("Core Logo Animation (The Biological Heartbeat)")]
    [Tooltip("UI Image or Graphic displaying the Chrysalis Logo")]
    [SerializeField] private Graphic logoGraphic;
    [Tooltip("Optional CanvasGroup for fading effects")]
    [SerializeField] private CanvasGroup logoCanvasGroup;
    [Tooltip("Breathing scale amplitude (+/- 3% = 0.03)")]
    [Range(0.01f, 0.15f)] [SerializeField] private float breathingScaleAmplitude = 0.03f;
    [Tooltip("Duration of one complete breathing cycle in seconds")]
    [SerializeField] private float breathingCycleSeconds = 5.0f;
    [Tooltip("Duration of one complete Purple-to-Gold color shift in seconds")]
    [SerializeField] private float colorCycleSeconds = 8.0f;

    [Header("Strict Design System Palette")]
    [SerializeField] private Color maternalRoyalPurple = new Color(0.65f, 0.15f, 0.95f, 1.0f);
    [SerializeField] private Color placentalRadiantGold = new Color(1.00f, 0.70f, 0.05f, 1.0f);
    [SerializeField] private Color deepSpaceBlack = new Color(0.012f, 0.012f, 0.020f, 1.0f);

    [Header("Placental Network Background")]
    [Tooltip("Particle system representing nutrient & data transfer across the syncytiotrophoblast barrier")]
    [SerializeField] private ParticleSystem backgroundPlacentalParticles;
    [SerializeField] private int particleCount = 180;
    [SerializeField] private float particleSpeed = 0.6f;

    [Header("Ghost Cursor Mode & Natural Pathing")]
    [Tooltip("Toggle between hands-free autonomous demo pathing and live user mouse input")]
    public bool useAutonomousSimulation = true;

    [Tooltip("Custom UI Transform for the simulated glow cursor (Auto-generated if null)")]
    [SerializeField] private RectTransform ghostCursorTransform;
    [Tooltip("Speed multiplier for cursor movements")]
    [Range(0.5f, 4.0f)] [SerializeField] private float cursorMoveSpeed = 1.6f;
    [Tooltip("Intensity of hand tremor micro-variations")]
    [Range(0.0f, 30.0f)] [SerializeField] private float perlinTremorAmplitude = 12.0f;
    [Tooltip("Speed of Perlin noise jitter evaluation")]
    [SerializeField] private float perlinNoiseFrequency = 1.8f;

    [Header("Magnetic Hovering & Ripple Feedback")]
    [Tooltip("UI elements and diagnostic readouts the ghost cursor naturally visits and magnetically hovers")]
    [SerializeField] private RectTransform[] interactiveTargets;
    [Tooltip("Pixel distance within which UI elements magnetically glow and scale")]
    [SerializeField] private float magneticHoverRadius = 140.0f;
    [Tooltip("Max scale expansion when cursor hovers near an element")]
    [SerializeField] private float magneticScaleBoost = 0.06f;

    // =====================================================================================================
    // 2. INTERNAL STATE & MEMORY POOLS
    // =====================================================================================================
    private Vector3 initialLogoScale = Vector3.one;
    private Material runtimeLogoMaterial;
    private Canvas parentCanvas;

    // Ghost Cursor Motion State
    private Vector2 currentCursorScreenPos;
    private Vector2 startWaypoint;
    private Vector2 controlPoint1;
    private Vector2 controlPoint2;
    private Vector2 targetWaypoint;
    private float bezierProgress = 1.0f;
    private float dwellTimer = 0.0f;
    private int currentTargetIndex = 0;
    private Image cursorPointerImage;
    private Image cursorAuraImage;

    // Hover Target Caches
    private Vector3[] initialTargetScales;
    private Graphic[] targetGraphics;
    private Color[] initialTargetColors;

    // Ripple FX Pool (Zero Garbage Allocations at 60fps)
    private const int RIPPLE_POOL_SIZE = 8;
    private readonly List<RippleInstance> ripplePool = new List<RippleInstance>();

    private class RippleInstance
    {
        public RectTransform rect;
        public Image img;
        public float lifetime;
        public float maxDuration;
        public float startRadius;
        public float endRadius;
        public Color startColor;
        public Color endColor;
        public bool active;
    }


    // =====================================================================================================
    // 3. INITIALIZATION & PROCEDURAL GENERATION
    // =====================================================================================================
    private void Awake()
    {
        CacheCanvas();
        SetupPitchBlackEnvironment();
        InitializeLogoState();
        InitializeBackgroundNetwork();
        InitializeGhostCursorVisuals();
        InitializeInteractiveTargets();
        InitializeRipplePool();
    }

    private void CacheCanvas()
    {
        parentCanvas = GetComponentInParent<Canvas>();
        if (parentCanvas == null) parentCanvas = GetComponent<Canvas>();
    }

    private void SetupPitchBlackEnvironment()
    {
        Camera cam = Camera.main;
        if (cam != null)
        {
            cam.clearFlags = CameraClearFlags.SolidColor;
            cam.backgroundColor = deepSpaceBlack;
        }
    }

    private void InitializeLogoState()
    {
        if (logoGraphic == null)
        {
            // Search for an Image component named 'Logo' on child objects
            Image[] images = GetComponentsInChildren<Image>();
            foreach (Image img in images)
            {
                if (img.gameObject.name.IndexOf("Logo", StringComparison.OrdinalIgnoreCase) >= 0)
                {
                    logoGraphic = img;
                    break;
                }
            }
            if (logoGraphic == null && images.Length > 0) logoGraphic = images[0];
        }

        if (logoGraphic != null)
        {
            initialLogoScale = logoGraphic.rectTransform.localScale;

            // Instantiate runtime material instance to avoid modifying project asset
            if (logoGraphic.material != null)
            {
                runtimeLogoMaterial = new Material(logoGraphic.material);
                runtimeLogoMaterial.EnableKeyword("_EMISSION");
                logoGraphic.material = runtimeLogoMaterial;
            }
        }
    }

    private void InitializeBackgroundNetwork()
    {
        if (backgroundPlacentalParticles != null)
        {
            ConfigureParticleSystem(backgroundPlacentalParticles);
            return;
        }

        // Procedural Generation: Create background particle system if none assigned
        GameObject psObj = new GameObject("Chrysalis_PlacentalDataNetwork");
        psObj.transform.SetParent(this.transform, false);
        psObj.transform.position = new Vector3(0.0f, 0.0f, 10.0f); // Position slightly behind UI plane

        backgroundPlacentalParticles = psObj.AddComponent<ParticleSystem>();
        ConfigureParticleSystem(backgroundPlacentalParticles);
    }

    private void ConfigureParticleSystem(ParticleSystem ps)
    {
        var main = ps.main;
        main.simulationSpace = ParticleSystemSimulationSpace.World;
        main.startLifetime = 10.0f;
        main.startSpeed = particleSpeed;
        main.startSize = 0.16f;
        main.maxParticles = particleCount;
        main.loop = true;
        main.playOnAwake = true;

        var emission = ps.emission;
        emission.rateOverTime = particleCount / 6.0f;

        // Swirling Double-Helix / Circular Shape
        var shape = ps.shape;
        shape.shapeType = ParticleSystemShapeType.Circle;
        shape.radius = 4.5f;
        shape.radiusThickness = 0.4f;

        // Purple to Gold Fluid Gradient
        var colOverLifetime = ps.colorOverLifetime;
        colOverLifetime.enabled = true;
        Gradient g = new Gradient();
        g.SetKeys(
            new GradientColorKey[] {
                new GradientColorKey(maternalRoyalPurple, 0.0f),
                new GradientColorKey(placentalRadiantGold, 0.5f),
                new GradientColorKey(maternalRoyalPurple, 1.0f)
            },
            new GradientAlphaKey[] {
                new GradientAlphaKey(0.0f, 0.0f),
                new GradientAlphaKey(0.75f, 0.3f),
                new GradientAlphaKey(0.0f, 1.0f)
            }
        );
        colOverLifetime.color = g;

        // Subtle organic noise/turbulence
        var noise = ps.noise;
        noise.enabled = true;
        noise.strength = 0.25f;
        noise.frequency = 0.3f;
        noise.scrollSpeed = 0.2f;

        var renderer = ps.GetComponent<ParticleSystemRenderer>();
        if (renderer != null)
        {
            Shader pShader = Shader.Find("Particles/Standard Unlit");
            if (pShader == null) pShader = Shader.Find("Mobile/Particles/Additive");
            if (pShader != null) renderer.material = new Material(pShader);
        }
    }

    /// <summary>
    /// Auto-generates the high-tech glowing cursor pointer with concentric auras.
    /// </summary>
    private void InitializeGhostCursorVisuals()
    {
        if (ghostCursorTransform == null)
        {
            GameObject cursorObj = new GameObject("Chrysalis_GhostCursor");
            cursorObj.transform.SetParent(this.transform, false);
            ghostCursorTransform = cursorObj.AddComponent<RectTransform>();
            ghostCursorTransform.sizeDelta = new Vector2(28f, 28f);

            // Aura Halo
            GameObject auraObj = new GameObject("AuraHalo");
            auraObj.transform.SetParent(ghostCursorTransform, false);
            RectTransform auraRect = auraObj.AddComponent<RectTransform>();
            auraRect.sizeDelta = new Vector2(48f, 48f);
            cursorAuraImage = auraObj.AddComponent<Image>();
            cursorAuraImage.color = new Color(placentalRadiantGold.r, placentalRadiantGold.g, placentalRadiantGold.b, 0.22f);
            cursorAuraImage.raycastTarget = false;

            // Core Pointer
            GameObject pointerObj = new GameObject("PointerCore");
            pointerObj.transform.SetParent(ghostCursorTransform, false);
            RectTransform ptrRect = pointerObj.AddComponent<RectTransform>();
            ptrRect.sizeDelta = new Vector2(16f, 16f);
            cursorPointerImage = pointerObj.AddComponent<Image>();
            cursorPointerImage.color = Color.white;
            cursorPointerImage.raycastTarget = false;
        }

        // Set initial screen position at center of display
        currentCursorScreenPos = new Vector2(Screen.width * 0.5f, Screen.height * 0.5f);
        UpdateCursorCanvasPosition(currentCursorScreenPos);
    }

    private void InitializeInteractiveTargets()
    {
        // Auto-detect UI buttons/cards if not manually assigned
        if (interactiveTargets == null || interactiveTargets.Length == 0)
        {
            Button[] buttons = GetComponentsInChildren<Button>();
            List<RectTransform> detected = new List<RectTransform>();
            foreach (Button b in buttons)
            {
                detected.Add(b.GetComponent<RectTransform>());
            }
            interactiveTargets = detected.ToArray();
        }

        // Cache initial scales and colors for magnetic hover lerping
        if (interactiveTargets != null && interactiveTargets.Length > 0)
        {
            initialTargetScales = new Vector3[interactiveTargets.Length];
            targetGraphics = new Graphic[interactiveTargets.Length];
            initialTargetColors = new Color[interactiveTargets.Length];

            for (int i = 0; i < interactiveTargets.Length; i++)
            {
                if (interactiveTargets[i] != null)
                {
                    initialTargetScales[i] = interactiveTargets[i].localScale;
                    targetGraphics[i] = interactiveTargets[i].GetComponent<Graphic>();
                    if (targetGraphics[i] != null)
                    {
                        initialTargetColors[i] = targetGraphics[i].color;
                    }
                }
            }
        }

        // Pick initial waypoint
        PickNextWaypoint();
    }

    private void InitializeRipplePool()
    {
        for (int i = 0; i < RIPPLE_POOL_SIZE; i++)
        {
            GameObject rObj = new GameObject($"ClickRipple_{i}");
            rObj.transform.SetParent(this.transform, false);
            RectTransform rt = rObj.AddComponent<RectTransform>();
            rt.sizeDelta = Vector2.zero;

            Image img = rObj.AddComponent<Image>();
            img.color = Color.clear;
            img.raycastTarget = false;

            RippleInstance rip = new RippleInstance
            {
                rect = rt,
                img = img,
                active = false
            };
            rObj.SetActive(false);
            ripplePool.Add(rip);
        }
    }


    // =====================================================================================================
    // 4. MAIN ANIMATION & GHOST PATHING UPDATE LOOP (60 FPS OPTIMIZED)
    // =====================================================================================================
    private void Update()
    {
        float dt = Time.deltaTime;

        UpdateLogoAtmosphere();
        UpdateCursorEngine(dt);
        UpdateMagneticHoverEffects(dt);
        UpdateActiveRipples(dt);
    }

    /// <summary>
    /// Executes the smooth mathematical breathing scale and oscillating HDR Purple/Gold emission.
    /// </summary>
    private void UpdateLogoAtmosphere()
    {
        if (logoGraphic == null) return;

        float time = Time.time;

        // 1. Smooth Mathematical Breathing (Mathf.Sin Scaling +/- 3% over 5s cycle)
        float breathingFrequency = (2.0f * Mathf.PI) / Mathf.Max(0.1f, breathingCycleSeconds);
        float sinBreath = Mathf.Sin(time * breathingFrequency);
        float scaleFactor = 1.0f + (sinBreath * breathingScaleAmplitude);
        logoGraphic.rectTransform.localScale = initialLogoScale * scaleFactor;

        // 2. Oscillating HDR Color Shift: Royal Purple <---> Radiant Gold
        float colorFrequency = (2.0f * Mathf.PI) / Mathf.Max(0.1f, colorCycleSeconds);
        float tColor = (Mathf.Sin(time * colorFrequency) + 1.0f) * 0.5f; // Normalized 0.0 to 1.0
        Color targetTone = Color.Lerp(maternalRoyalPurple, placentalRadiantGold, tColor);

        logoGraphic.color = targetTone;

        // If a shader supporting emission is assigned, modulate HDR intensity
        if (runtimeLogoMaterial != null)
        {
            float emissionHDR = 1.2f + (sinBreath * 0.4f);
            runtimeLogoMaterial.SetColor("_EmissionColor", targetTone * emissionHDR);
        }

        // Modulate subtle CanvasGroup breathing if present
        if (logoCanvasGroup != null)
        {
            logoCanvasGroup.alpha = 0.88f + (sinBreath * 0.12f);
        }
    }

    /// <summary>
    /// Evaluates cursor position via natural human-like Bezier pathing + Perlin micro-tremor,
    /// or smoothly tracks real user mouse input based on 'useAutonomousSimulation'.
    /// </summary>
    private void UpdateCursorEngine(float dt)
    {
        if (useAutonomousSimulation)
        {
            // Autonomous Humanized Drift Simulation
            if (dwellTimer > 0.0f)
            {
                // Cursor is currently hovering over an interactive target
                dwellTimer -= dt;

                // Subtle human resting tremor while looking at data
                float tremorX = (Mathf.PerlinNoise(Time.time * 2.5f, 0.0f) - 0.5f) * 4.0f;
                float tremorY = (Mathf.PerlinNoise(0.0f, Time.time * 2.5f) - 0.5f) * 4.0f;
                UpdateCursorCanvasPosition(currentCursorScreenPos + new Vector2(tremorX, tremorY));

                if (dwellTimer <= 0.0f)
                {
                    PickNextWaypoint();
                }
            }
            else
            {
                // Progress along natural cubic Bezier trajectory
                bezierProgress += dt * (cursorMoveSpeed * 0.45f);
                float easedT = SmoothStepCubic(Mathf.Clamp01(bezierProgress));

                Vector2 bezierPos = EvaluateCubicBezier(startWaypoint, controlPoint1, controlPoint2, targetWaypoint, easedT);

                // Add non-robotic micro-tremor & Perlin drift
                float jitterTime = Time.time * perlinNoiseFrequency;
                float noiseX = (Mathf.PerlinNoise(jitterTime, 42.1f) - 0.5f) * perlinTremorAmplitude;
                float noiseY = (Mathf.PerlinNoise(17.8f, jitterTime) - 0.5f) * perlinTremorAmplitude;

                currentCursorScreenPos = bezierPos + new Vector2(noiseX, noiseY);
                UpdateCursorCanvasPosition(currentCursorScreenPos);

                if (bezierProgress >= 1.0f)
                {
                    // Target reached: trigger simulated click and enter dwell state
                    TriggerSimulatedClick(currentCursorScreenPos);
                    dwellTimer = UnityEngine.Random.Range(1.2f, 2.8f); // Dwell for 1-3s examining stats
                }
            }
        }
        else
        {
            // Live User Mouse Input Mode
            Vector2 mouseScreen = Input.mousePosition;
            currentCursorScreenPos = Vector2.Lerp(currentCursorScreenPos, mouseScreen, dt * 25.0f);
            UpdateCursorCanvasPosition(currentCursorScreenPos);

            if (Input.GetMouseButtonDown(0))
            {
                TriggerSimulatedClick(currentCursorScreenPos);
            }
        }

        // Animate cursor pointer scale on subtle hover
        if (cursorPointerImage != null)
        {
            float pointerPulse = 1.0f + Mathf.Sin(Time.time * 6.0f) * 0.06f;
            cursorPointerImage.rectTransform.localScale = Vector3.one * pointerPulse;
        }
    }

    private void PickNextWaypoint()
    {
        startWaypoint = currentCursorScreenPos;

        if (interactiveTargets != null && interactiveTargets.Length > 0)
        {
            currentTargetIndex = (currentTargetIndex + 1) % interactiveTargets.Length;
            RectTransform targetRT = interactiveTargets[currentTargetIndex];

            if (targetRT != null)
            {
                // Map target's canvas world position to screen coordinates
                targetWaypoint = RectTransformUtility.WorldToScreenPoint(GetEventCamera(), targetRT.position);

                // Add natural offset from center (humans rarely click exact dead center)
                targetWaypoint += new Vector2(
                    UnityEngine.Random.Range(-18f, 18f),
                    UnityEngine.Random.Range(-12f, 12f)
                );
            }
            else
            {
                targetWaypoint = new Vector2(UnityEngine.Random.Range(Screen.width * 0.2f, Screen.width * 0.8f), UnityEngine.Random.Range(Screen.height * 0.2f, Screen.height * 0.8f));
            }
        }
        else
        {
            // Wander gracefully across display in circular/orbital flow
            float angle = UnityEngine.Random.Range(0f, Mathf.PI * 2f);
            float radius = Mathf.Min(Screen.width, Screen.height) * 0.35f;
            targetWaypoint = new Vector2(Screen.width * 0.5f + Mathf.Cos(angle) * radius, Screen.height * 0.5f + Mathf.Sin(angle) * radius);
        }

        // Generate curved Bezier control points for organic arched movement (not straight lines)
        Vector2 delta = targetWaypoint - startWaypoint;
        Vector2 perpendicular = new Vector2(-delta.y, delta.x).normalized * UnityEngine.Random.Range(-80f, 80f);

        controlPoint1 = startWaypoint + (delta * 0.33f) + perpendicular;
        controlPoint2 = startWaypoint + (delta * 0.66f) + perpendicular * 0.7f;
        bezierProgress = 0.0f;
    }

    private Vector2 EvaluateCubicBezier(Vector2 p0, Vector2 p1, Vector2 p2, Vector2 p3, float t)
    {
        float u = 1.0f - t;
        float tt = t * t;
        float uu = u * u;
        float uuu = uu * u;
        float ttt = tt * t;

        return (uuu * p0) + (3.0f * uu * t * p1) + (3.0f * u * tt * p2) + (ttt * p3);
    }

    private float SmoothStepCubic(float t)
    {
        return t * t * (3.0f - 2.0f * t);
    }

    private void UpdateCursorCanvasPosition(Vector2 screenPoint)
    {
        if (ghostCursorTransform == null) return;

        if (parentCanvas != null && parentCanvas.renderMode != RenderMode.ScreenSpaceOverlay)
        {
            RectTransformUtility.ScreenPointToLocalPointInRectangle(
                parentCanvas.transform as RectTransform,
                screenPoint,
                parentCanvas.worldCamera,
                out Vector2 localPoint
            );
            ghostCursorTransform.localPosition = localPoint;
        }
        else
        {
            ghostCursorTransform.position = screenPoint;
        }
    }

    private Camera GetEventCamera()
    {
        if (parentCanvas == null) return Camera.main;
        return parentCanvas.renderMode == RenderMode.ScreenSpaceOverlay ? null : parentCanvas.worldCamera;
    }


    // =====================================================================================================
    // 5. MAGNETIC PROXIMITY HOVER & GLOW FEEDBACK
    // =====================================================================================================
    private void UpdateMagneticHoverEffects(float dt)
    {
        if (interactiveTargets == null || interactiveTargets.Length == 0) return;

        Camera eventCam = GetEventCamera();

        for (int i = 0; i < interactiveTargets.Length; i++)
        {
            RectTransform target = interactiveTargets[i];
            if (target == null) continue;

            Vector2 targetScreen = RectTransformUtility.WorldToScreenPoint(eventCam, target.position);
            float distance = Vector2.Distance(currentCursorScreenPos, targetScreen);

            if (distance < magneticHoverRadius)
            {
                // Magnetic proximity factor: 1.0 at center -> 0.0 at radius edge
                float prox = 1.0f - (distance / magneticHoverRadius);
                float smoothProx = Mathf.SmoothStep(0.0f, 1.0f, prox);

                // 1. Magnetic Scale Expansion
                Vector3 targetScale = initialTargetScales[i] * (1.0f + (smoothProx * magneticScaleBoost));
                target.localScale = Vector3.Lerp(target.localScale, targetScale, dt * 14.0f);

                // 2. Magnetic Glow Tint
                if (targetGraphics[i] != null)
                {
                    Color hoverGlow = Color.Lerp(initialTargetColors[i], placentalRadiantGold, smoothProx * 0.55f);
                    targetGraphics[i].color = Color.Lerp(targetGraphics[i].color, hoverGlow, dt * 14.0f);
                }
            }
            else
            {
                // Return to rested state
                target.localScale = Vector3.Lerp(target.localScale, initialTargetScales[i], dt * 8.0f);
                if (targetGraphics[i] != null)
                {
                    targetGraphics[i].color = Color.Lerp(targetGraphics[i].color, initialTargetColors[i], dt * 8.0f);
                }
            }
        }
    }


    // =====================================================================================================
    // 6. EXPANDING DUAL-TONE RIPPLE SYSTEM (CLICK FEEDBACK)
    // =====================================================================================================
    private void TriggerSimulatedClick(Vector2 clickScreenPos)
    {
        SpawnConcentricRipple(clickScreenPos, 16f, 190f, 0.7f, placentalRadiantGold, maternalRoyalPurple);

        // Flash cursor pointer briefly to indicate click engagement
        if (cursorPointerImage != null)
        {
            cursorPointerImage.color = placentalRadiantGold;
            LeanCancel(cursorPointerImage.gameObject);
        }
    }

    private void SpawnConcentricRipple(Vector2 screenPos, float startR, float endR, float duration, Color startCol, Color endCol)
    {
        // Find inactive ripple in object pool
        RippleInstance ripple = null;
        for (int i = 0; i < ripplePool.Count; i++)
        {
            if (!ripplePool[i].active)
            {
                ripple = ripplePool[i];
                break;
            }
        }
        if (ripple == null) ripple = ripplePool[0]; // Recycle oldest if full

        ripple.active = true;
        ripple.lifetime = 0.0f;
        ripple.maxDuration = duration;
        ripple.startRadius = startR;
        ripple.endRadius = endR;
        ripple.startColor = startCol;
        ripple.endColor = endCol;

        ripple.rect.gameObject.SetActive(true);

        if (parentCanvas != null && parentCanvas.renderMode != RenderMode.ScreenSpaceOverlay)
        {
            RectTransformUtility.ScreenPointToLocalPointInRectangle(
                parentCanvas.transform as RectTransform,
                screenPos,
                parentCanvas.worldCamera,
                out Vector2 localPos
            );
            ripple.rect.localPosition = localPos;
        }
        else
        {
            ripple.rect.position = screenPos;
        }

        ripple.rect.sizeDelta = new Vector2(startR, startR);
        ripple.img.color = startCol;
    }

    private void UpdateActiveRipples(float dt)
    {
        for (int i = 0; i < ripplePool.Count; i++)
        {
            RippleInstance rip = ripplePool[i];
            if (!rip.active) continue;

            rip.lifetime += dt;
            float t = rip.lifetime / rip.maxDuration;

            if (t >= 1.0f)
            {
                rip.active = false;
                rip.rect.gameObject.SetActive(false);
                continue;
            }

            // Ease-out expansion
            float easeRadius = Mathf.Lerp(rip.startRadius, rip.endRadius, 1.0f - Mathf.Pow(1.0f - t, 3.0f));
            rip.rect.sizeDelta = new Vector2(easeRadius, easeRadius);

            // Dual tone color fade out
            Color col = Color.Lerp(rip.startColor, rip.endColor, t);
            col.a = Mathf.Lerp(0.85f, 0.0f, t);
            rip.img.color = col;
        }

        // Return cursor core to white after click flash
        if (cursorPointerImage != null && cursorPointerImage.color != Color.white)
        {
            cursorPointerImage.color = Color.Lerp(cursorPointerImage.color, Color.white, dt * 10.0f);
        }
    }

    private void LeanCancel(GameObject go)
    {
        // Safe stub for animation resets
    }


    // =====================================================================================================
    // 7. CLEANUP
    // =====================================================================================================
    private void OnDestroy()
    {
        if (runtimeLogoMaterial != null)
        {
            Destroy(runtimeLogoMaterial);
        }
    }
}
