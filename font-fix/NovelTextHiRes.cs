// 宴(Utage) UguiNovelText가 동적 글꼴 글자를 화면 해상도에 맞는 크기로 그리게 하는 패치.
// 원래: 글자를 글꼴 크기(예: 27px)로 래스터화 → 월드 공간 캔버스가 화면에 맞게 늘림 → QHD에서 2배 확대돼 흐림.
// 바꾼 뒤: K = ceil(화면 높이 / 720) (1~4) 배 크기로 래스터화하고, 정점은 1/K로 줄여 배치는 원래와 같음.
// 사용: mono NovelTextHiRes.exe <원본 Assembly-CSharp.dll> <출력> <Managed 폴더>
using System;
using System.Linq;
using Mono.Cecil;
using Mono.Cecil.Cil;

class P {
  static int Main(string[] a) {
    var res = new DefaultAssemblyResolver(); res.AddSearchDirectory(a[2]);
    var asm = AssemblyDefinition.ReadAssembly(a[0], new ReaderParameters { AssemblyResolver = res });
    var mod = asm.MainModule;
    var ch = mod.Types.First(t => t.FullName == "Utage.UguiNovelTextCharacter");
    var getFontSize = ch.Methods.First(m => m.Name == "get_FontSize");
    var getBmpScale = ch.Methods.First(m => m.Name == "get_BmpFontScale");

    // 1) static float HiResInvScale(): 1f / clamp(ceil(Screen.height / 720f), 1, 4)
    var screenType = res.Resolve(AssemblyNameReference.Parse("UnityEngine.CoreModule")).MainModule.Types.First(t => t.FullName == "UnityEngine.Screen");
    var getHeight = mod.ImportReference(screenType.Methods.First(m => m.Name == "get_height"));
    var inv = new MethodDefinition("HiResInvScale", MethodAttributes.Public | MethodAttributes.Static | MethodAttributes.HideBySig, mod.TypeSystem.Single);
    inv.Body.Variables.Add(new VariableDefinition(mod.TypeSystem.Int32));
    var il = inv.Body.GetILProcessor();
    // k = (Screen.height + 719) / 720
    il.Emit(OpCodes.Call, getHeight); il.Emit(OpCodes.Ldc_I4, 719); il.Emit(OpCodes.Add);
    il.Emit(OpCodes.Ldc_I4, 720); il.Emit(OpCodes.Div); il.Emit(OpCodes.Stloc_0);
    var l1 = il.Create(OpCodes.Nop); var l2 = il.Create(OpCodes.Nop);
    il.Emit(OpCodes.Ldloc_0); il.Emit(OpCodes.Ldc_I4_1); il.Emit(OpCodes.Bge, l1);
    il.Emit(OpCodes.Ldc_I4_1); il.Emit(OpCodes.Stloc_0); il.Append(l1);
    il.Emit(OpCodes.Ldloc_0); il.Emit(OpCodes.Ldc_I4_4); il.Emit(OpCodes.Ble, l2);
    il.Emit(OpCodes.Ldc_I4_4); il.Emit(OpCodes.Stloc_0); il.Append(l2);
    il.Emit(OpCodes.Ldc_R4, 1f); il.Emit(OpCodes.Ldloc_0); il.Emit(OpCodes.Conv_R4); il.Emit(OpCodes.Div); il.Emit(OpCodes.Ret);
    ch.Methods.Add(inv);

    // 2) int get_RenderFontSize(): (int)(FontSize / BmpFontScale + 0.5f)
    var rfs = new MethodDefinition("get_RenderFontSize", MethodAttributes.Public | MethodAttributes.HideBySig | MethodAttributes.SpecialName, mod.TypeSystem.Int32);
    il = rfs.Body.GetILProcessor();
    il.Emit(OpCodes.Ldarg_0); il.Emit(OpCodes.Call, getFontSize); il.Emit(OpCodes.Conv_R4);
    il.Emit(OpCodes.Ldarg_0); il.Emit(OpCodes.Call, getBmpScale); il.Emit(OpCodes.Div);
    il.Emit(OpCodes.Ldc_R4, 0.5f); il.Emit(OpCodes.Add); il.Emit(OpCodes.Conv_I4); il.Emit(OpCodes.Ret);
    ch.Methods.Add(rfs);
    var prop = new PropertyDefinition("RenderFontSize", PropertyAttributes.None, mod.TypeSystem.Int32) { GetMethod = rfs };
    ch.Properties.Add(prop);

    int n = 0;
    // 3) Init: 동적 글꼴일 때 BmpFontScale = 1.0 → HiResInvScale()
    {
      var m = ch.Methods.First(x => x.Name == "Init");
      var ins = m.Body.Instructions;
      for (int i = 0; i + 1 < ins.Count; i++)
        if (ins[i].OpCode == OpCodes.Ldc_R4 && (float)ins[i].Operand == 1f && ins[i+1].OpCode == OpCodes.Call && ((MethodReference)ins[i+1].Operand).Name == "set_BmpFontScale"
            && ins[i-2].OpCode == OpCodes.Brfalse) {   // 동적 분기(첫 번째)만
          ins[i].OpCode = OpCodes.Call; ins[i].Operand = inv; n++; break;
        }
    }
    // 4) TrySetCharacterInfo(동적 분기), RequestCharactersInfo..ctor/TryAddData: get_FontSize → get_RenderFontSize
    Action<MethodDefinition> swap = m => {
      foreach (var x in m.Body.Instructions)
        if ((x.OpCode == OpCodes.Call || x.OpCode == OpCodes.Callvirt) && x.Operand is MethodReference r && r.Name == "get_FontSize" && r.DeclaringType.Name == "UguiNovelTextCharacter") {
          x.Operand = rfs; n++;
        }
    };
    swap(ch.Methods.First(x => x.Name == "TrySetCharacterInfo"));
    var req = mod.GetTypes().First(t => t.Name == "RequestCharactersInfo");
    swap(req.Methods.First(x => x.Name == ".ctor"));
    swap(req.Methods.First(x => x.Name == "TryAddData"));
    // 5) SetCharacterInfoToVertex: 동적 글꼴도 BmpFontScale을 곱하게 (brtrue 건너뛰기 → pop)
    {
      var w = mod.GetTypes().First(t => t.Name == "WrapperUnityVersion");
      var m = w.Methods.First(x => x.Name == "SetCharacterInfoToVertex");
      var ins = m.Body.Instructions;
      for (int i = 1; i < ins.Count; i++)
        if (ins[i].OpCode == OpCodes.Brtrue && ins[i-1].Operand is MethodReference r && r.Name == "get_dynamic") {
          ins[i].OpCode = OpCodes.Pop; ins[i].Operand = null; n++; break;
        }
    }
    Console.WriteLine("patched sites: " + n);
    if (n != 5) { Console.WriteLine("unexpected count"); return 1; }
    asm.Write(a[1]);
    return 0;
  }
}
