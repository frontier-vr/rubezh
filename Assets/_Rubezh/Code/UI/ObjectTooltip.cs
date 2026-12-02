using Rubezh.Core;
using Rubezh.Gameplay;
using TMPro;
using UnityEngine;

namespace Rubezh.UI
{
    // Плашка у объекта (Р-13): по событию подсказки VP-12 встаёт над подсвеченным предметом, а не на табло
    // под потолком, — смотреть на то, что берёшь, и читать, что сделать. Заголовок — шаг из script.md §6,
    // строка — фраза подсказки с кнопками по руке. Поднята над верхом предмета и чуть к глазам, чтобы не
    // уходить в шкаф или стену; не ниже minHeight (метки якорей на полу), всегда лицом к глазам, издалека
    // крупнее. Части пистолета в руке не подписываются: там уже выноска у контроллера (NG-32).
    public sealed class ObjectTooltip : MonoBehaviour
    {
        private static readonly string[] HeldParts = { "Pistol", "Slide", "SafetyLever", "MagRelease" };

        [SerializeField] private HintDirector hints;
        [SerializeField] private ExerciseRunner runner;
        [SerializeField] private WeaponController weapon;
        [SerializeField] private TextAsset script;
        [SerializeField] private Transform head;
        [Header("Панель")]
        [SerializeField] private Transform view;
        [SerializeField] private TMP_Text label;
        [SerializeField] private Transform background;
        [SerializeField] private Vector2 padding = new Vector2(0.015f, 0.01f);
        [Tooltip("Цвет заголовка шага — цвет подсветки, docs/palette.md")]
        [SerializeField] private string titleColor = "#1FB6C9";
        [Tooltip("Над верхом предмета, м")]
        [SerializeField] private float lift = 0.1f;
        [Tooltip("К глазам от предмета, м")]
        [SerializeField] private float towardEyes = 0.15f;
        [Tooltip("Не ниже этой высоты над полом, м")]
        [SerializeField] private float minHeight = 1.05f;
        [Tooltip("Дальше этого плашка растёт с расстоянием, м")]
        [SerializeField] private float readableDistance = 1.2f;
        [SerializeField] private float maxScale = 3f;

        private InstructorScript _script;
        private Transform _target;

        public bool Visible => view != null && view.gameObject.activeSelf;
        public string Shown => label != null ? label.text : null;
        public Transform Target => _target;

        public void Configure(HintDirector hintDirector, ExerciseRunner exerciseRunner, WeaponController weaponController,
                              TextAsset scriptAsset, Transform eyes)
        {
            OnDisable();
            hints = hintDirector; runner = exerciseRunner; weapon = weaponController; script = scriptAsset; head = eyes;
            _script = null;
            OnEnable();
        }

        private void OnEnable()
        {
            if (hints == null) return;
            hints.HintShown += OnHintShown;
            hints.HintCleared += Hide;
            if (hints.CurrentTarget != null) OnHintShown(hints.CurrentTarget, hints.CurrentPhrase);
            else Hide();
        }

        private void OnDisable()
        {
            if (hints == null) return;
            hints.HintShown -= OnHintShown;
            hints.HintCleared -= Hide;
        }

        private void OnHintShown(string key, string phrase)
        {
            _target = Find(key);
            if (_target == null || (weapon != null && weapon.IsHeld && System.Array.IndexOf(HeldParts, key) >= 0))
            {
                Hide();
                return;
            }
            _script ??= InstructorScript.From(script);
            var card = _script != null && runner != null && runner.Director != null ? _script.StationFor(runner.Phase) : null;
            if (view != null) view.gameObject.SetActive(true);
            if (label != null)
            {
                label.text = card != null ? "<b><color=" + titleColor + ">" + card.Title + "</color></b>\n" + phrase : phrase;
                label.ForceMeshUpdate();
                if (background != null)
                {
                    var size = label.GetRenderedValues(false);
                    background.localScale = new Vector3(size.x + 2 * padding.x, size.y + 2 * padding.y, 1f);
                }
            }
            Place();
        }

        private void Hide()
        {
            _target = null;
            if (view != null) view.gameObject.SetActive(false);
        }

        private void LateUpdate()
        {
            if (_target == null || !_target.gameObject.activeInHierarchy)
            {
                if (Visible) Hide();
                return;
            }
            Place();
        }

        private void Place()
        {
            if (view == null || _target == null) return;
            var eye = head != null ? head : Camera.main != null ? Camera.main.transform : null;
            var b = WorldBounds(_target);
            var pos = new Vector3(b.center.x, Mathf.Max(b.max.y + lift, minHeight), b.center.z);
            if (eye != null)
            {
                var flat = Vector3.ProjectOnPlane(eye.position - pos, Vector3.up);
                if (flat.sqrMagnitude > 1e-4f) pos += flat.normalized * towardEyes;
                float distance = Vector3.Distance(eye.position, pos);
                view.localScale = Vector3.one * Mathf.Clamp(distance / readableDistance, 1f, maxScale);
                view.rotation = Quaternion.LookRotation(pos - eye.position, Vector3.up);
            }
            view.position = pos;
        }

        private static Transform Find(string key)
        {
            if (string.IsNullOrEmpty(key)) return null;
            foreach (var t in FindObjectsByType<HighlightTarget>(FindObjectsInactive.Exclude, FindObjectsSortMode.None))
                if (t.Key == key) return t.transform;
            return null;
        }

        // Габарит предмета по рендерерам, без оболочек подсветки.
        private static Bounds WorldBounds(Transform target)
        {
            var bounds = new Bounds(target.position, Vector3.zero);
            foreach (var r in target.GetComponentsInChildren<Renderer>())
                if (r.GetComponent<HighlightShell>() == null) bounds.Encapsulate(r.bounds);
            return bounds;
        }
    }
}
