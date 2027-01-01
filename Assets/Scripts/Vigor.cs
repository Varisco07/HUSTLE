namespace Hustle {
/// <summary>Salute e pugni: soltanto numeri. Ognuno ha la sua, non passa dalla rete.</summary>
public static class Vigor {
 public const int Max=100,Kits=3;
 /// <summary>Quanto rimette in piedi ciò che si mangia, si beve o si usa.</summary>
 public static int Heal(string id)=>id switch{"kit"=>100,"pasta"=>45,"panino"=>35,"mela"=>20,"banana"=>16,"cornetto"=>18,"energy"=>15,"filato"=>12,"camomilla"=>12,"coffee"=>10,"moka"=>12,"spritz"=>8,"sip"=>6,"gomme"=>2,_=>0};
 /// <summary>Danno di un pugno: il terzo di fila è un gancio; la guardia ne lascia passare un quarto, chi si abbassa lo schiva.</summary>
 public static int Punch(int roll,int combo)=>(9+roll%5)*(combo%3==2?8:5)/5;
 public static int Taken(int roll,bool guard,bool low)=>low?0:guard?2+roll%2:8+roll%6;
 /// <summary>Quanto regge un avversario secondo statura e stazza.</summary>
 public static int Stamina(float mass)=>38+(int)(40*(mass-.7f));
 /// <summary>Quanto costa finire al tappeto: un decimo della cassa, mai meno di dieci dollari, mai più di 2500.</summary>
 public static int Bill(int cash)=>System.Math.Min(cash,System.Math.Min(2500,System.Math.Max(10,cash/10)));
 public const int Friend=10;
 public static int Crash(float speed)=>speed<4?14:speed>11?48:(int)(speed*4.4f);
 public static float Clamp(float v)=>v<0?0:v>Max?Max:v;
}
}
