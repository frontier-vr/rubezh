using System.Collections;
using NUnit.Framework;
using Rubezh.Core;
using Rubezh.Gameplay;
using Rubezh.UI;
using Rubezh.XR;
using TMPro;
using UnityEngine;
using UnityEngine.TestTools;

namespace Rubezh.Tests.PlayMode
{
    // Плашка у объекта (Р-13): подсказка встаёт над подсвеченным предметом на уровне глаз, с шагом
    // и фразой, и уходит действием. Мануал O-48 листается по разворотам.
    public class ObjectTooltipTests
    {
        private GameObject _root;
        private RulesConfig _rules;
        private ExerciseRunner _runner;
        private HintDirector _hints;
        private ObjectTooltip _tooltip;
        private Transform _eyes, _anchorMark;

        [UnitySetUp]
        public IEnumerator SetUp()
        {
            _root = new GameObject("Root");
            _runner = _root.AddComponent<ExerciseRunner>();
            _rules = ScriptableObject.CreateInstance<RulesConfig>();
            _rules.hintIdleSeconds = 0.1f;
            TextAsset script = null, hintRules = null;
#if UNITY_EDITOR
            script = UnityEditor.AssetDatabase.LoadAssetAtPath<TextAsset>("Assets/_Rubezh/Data/Hints/script.ru.json");
            hintRules = UnityEditor.AssetDatabase.LoadAssetAtPath<TextAsset>("Assets/_Rubezh/Data/Hints/hint_rules.ru.json");
#endif
            var rig = new GameObject("Rig").transform; rig.SetParent(_root.transform, false); rig.position = new Vector3(0, 0, 3.25f);
            var a1 = new GameObject("A1").transform; a1.SetParent(_root.transform, false); a1.position = new Vector3(-2.4f, 0, 1.7f);
            var a3 = new GameObject("A3").transform; a3.SetParent(_root.transform, false); a3.position = rig.position;
            var anchors = _root.AddComponent<AnchorLocator>();
            anchors.Configure(rig, a1, null, a3);
            _anchorMark = GameObject.CreatePrimitive(PrimitiveType.Cylinder).transform;
            _anchorMark.SetParent(_root.transform, false);
            _anchorMark.position = a1.position;
            _anchorMark.localScale = new Vector3(0.8f, 0.005f, 0.8f);
            _anchorMark.gameObject.AddComponent<HighlightTarget>().Configure("Anchor_A1", HighlightTarget.Mode.Fill);
            _eyes = new GameObject("Eyes").transform; _eyes.SetParent(_root.transform, false); _eyes.position = new Vector3(0, 1.6f, 3.25f);

            _hints = _root.AddComponent<HintDirector>();
            _hints.Configure(_runner, _rules, hintRules, script, null, anchors, null);
            var view = new GameObject("View").transform; view.SetParent(_root.transform, false);
            var label = new GameObject("Label").AddComponent<TextMeshPro>(); label.transform.SetParent(view, false);
            _tooltip = _root.AddComponent<ObjectTooltip>();
            SetField(_tooltip, "view", view);
            SetField(_tooltip, "label", label);
            _tooltip.Configure(_hints, _runner, null, script, _eyes);
            yield return null;
        }

        [UnityTearDown]
        public IEnumerator TearDown()
        {
            Object.Destroy(_root);
            Object.Destroy(_rules);
            yield return null;
        }

        private static void SetField(object target, string name, object value) =>
            target.GetType().GetField(name, System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance).SetValue(target, value);

        [UnityTest]
        public IEnumerator Hint_ShowsOverTarget_AtEyeLevel_ActionHides()
        {
            Assert.IsFalse(_tooltip.Visible, "до подсказки плашки нет");
            yield return new WaitForSeconds(0.3f);
            Assert.AreEqual("Anchor_A1", _hints.CurrentTarget);
            Assert.IsTrue(_tooltip.Visible);
            Assert.AreEqual(_anchorMark, _tooltip.Target);
            StringAssert.Contains(_hints.CurrentPhrase, _tooltip.Shown);
            StringAssert.Contains("1. Получение оружия", _tooltip.Shown, "заголовок шага из script.md §6");
            var view = _root.transform.Find("View");
            Assert.GreaterOrEqual(view.position.y, 1.0f, "метка на полу — плашка всё равно на уровне глаз");
            Assert.Less(Vector2.Distance(new Vector2(view.position.x, view.position.z), new Vector2(_anchorMark.position.x, _anchorMark.position.z)), 0.3f,
                        "над предметом, а не под потолком в другом месте");
            Assert.Greater(Vector3.Dot(view.forward, (view.position - _eyes.position).normalized), 0.99f, "лицом к глазам");

            _hints.Activity();
            yield return null;
            Assert.IsFalse(_tooltip.Visible, "действие снимает плашку");
        }

        [Test]
        public void ManualBook_TurnsSpreads_CornerStopsAtEnds_TriggerWraps()
        {
            var pages = new Texture2D[5];
            for (int i = 0; i < pages.Length; i++) pages[i] = new Texture2D(2, 2) { name = "Page_" + i };
            var left = GameObject.CreatePrimitive(PrimitiveType.Quad).GetComponent<Renderer>();
            var right = GameObject.CreatePrimitive(PrimitiveType.Quad).GetComponent<Renderer>();
            left.transform.SetParent(_root.transform); right.transform.SetParent(_root.transform);
            var book = new GameObject("Book").AddComponent<ManualBook>();
            book.transform.SetParent(_root.transform);
            book.Configure(pages, left, right, null, null, null);

            Assert.AreEqual(3, book.SpreadCount, "5 страниц — 3 разворота");
            Assert.AreSame(pages[0], book.Left);
            Assert.AreSame(pages[1], book.Right);
            book.Prev();
            Assert.AreEqual(0, book.Spread, "назад с обложки некуда");
            book.Next(false); book.Next(false);
            Assert.AreEqual(2, book.Spread);
            Assert.AreSame(pages[4], book.Left);
            Assert.IsNull(book.Right);
            Assert.IsFalse(right.enabled, "пустая правая страница последнего разворота скрыта");
            book.Next(false);
            Assert.AreEqual(2, book.Spread, "уголок на последнем развороте не листает дальше");
            book.Next(true);
            Assert.AreEqual(0, book.Spread, "Trigger с последнего разворота — на обложку");
            Assert.IsTrue(right.enabled);
            foreach (var p in pages) Object.Destroy(p);
        }
    }
}
