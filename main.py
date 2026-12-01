#!/usr/bin/env micropython

from ev3dev2.motor import LargeMotor, MediumMotor, OUTPUT_B, OUTPUT_C, OUTPUT_D
from ev3dev2.sensor.lego import ColorSensor, UltrasonicSensor, InfraredSensor
from ev3dev2.sensor import INPUT_1, INPUT_3, INPUT_2, INPUT_4
from ev3dev2.button import Button
from ev3dev2.console import Console    
import time as _t                      
from time import sleep                 
from moves import desvio, pegar, pick, soltar, tras, frente, desvio_por_grau, resgate
from log import registrar, salvar, armar_sinal    


if hasattr(_t, "ticks_ms"):
    def agora():
        return _t.ticks_ms() / 1000
else:
    def agora():
        return _t.time()

motor_e = LargeMotor(OUTPUT_B)
motor_d = LargeMotor(OUTPUT_C)
garra = MediumMotor(OUTPUT_D)
ir_e = ColorSensor(INPUT_1)
ir_d = ColorSensor(INPUT_3)
red = InfraredSensor(INPUT_4)

ultrassonico = UltrasonicSensor(INPUT_2)
btn = Button()
tela = Console(font="Lat15-Terminus12x6")   


def linha(n, texto):                        
    tela.text_at("{:<28}".format(texto), column=1, row=n)


kp = 675
kd = 875 
ki = 50 

integral = 0
erro_anterior = 0       
vel = 65
tempo_preto = None
k_d = 1
soltou = False


tela.reset_console()
linha(1, "SENSORES")
linha(6, "CIMA = normal")
linha(7, "ESQ = modalidade 2")

while not (btn.up or btn.left):
    linha(2, "Esq (luz): " + str(ir_e.reflected_light_intensity))
    linha(3, "Dir (luz): " + str(int(min(100,ir_d.reflected_light_intensity*k_d))))
    linha(4, "Ultra cm: " + str(int(ultrassonico.distance_centimeters)))
    linha(5, "IR prox: " + str(red.proximity))
    sleep(0.1)

modo2 = btn.left
tela.reset_console()                                                     
tela.text_at("MODALIDADE 2" if modo2 else "NORMAL", column=1, row=1)    
sleep(0.3)   

tempo_correcao = agora()                
pick(-1, 0.5)

n_volta = 0                                  
t_ini = agora()                              
ramo = 0                                     
armar_sinal(motor_e, motor_d, garra)         

while True:
    if btn.down:
        motor_e.off()
        motor_d.off()
        garra.off()
        salvar()                                                          
        linha(2, "loops/s: " + str(int(n_volta / (agora() - t_ini))))    
        linha(3,"k_d: " + str(k_d))
        sleep(0.5)
        
        btn.wait_for_bump('down')
        
        tempo_correcao = agora()        
        erro_anterior = 0
        integral = 0   
        if tempo_preto is not None:
            tempo_preto = agora()       
    
    n_volta += 1                                 
    ramo = 0                                     

    distancia2 = red.proximity
    distancia = ultrassonico.distance_centimeters_continuous

    e = ir_e.reflected_light_intensity
    d = min(100,ir_d.reflected_light_intensity*k_d)
    
    if resgate(e,d,agora()):
        motor_e.off()
        motor_d.off()
        garra.off()
        break
#TODO ADAPTAR PARA MANOBRAS BLOQUEANTES
    if not soltou and e < 20 and d < 20: 
        if tempo_preto is None:
            tempo_preto = agora()                   
        elif agora() - tempo_preto >= 0.5:          
            soltar()
            tras(2)
            e = ir_e.reflected_light_intensity
            d = min(100,ir_d.reflected_light_intensity*k_d)
            while e > 20 and d > 20:
                e = ir_e.reflected_light_intensity
                d = ir_d.reflected_light_intensity
                motor_e.on(-70)
                motor_d.on(-70)
            frente(1.4)
            pick(1,0.8)
            motor_e.off()
            motor_d.off()
            garra.off()
            break
    else:
        tempo_preto = None

    if not soltou: 
        if distancia <= 4 and distancia2 <= 4:
            desvio_por_grau()
            erro_anterior = 0 
            integral = 0  
        elif distancia <= 4 and distancia2 >= 4:
            pegar()
            erro_anterior = 0   
            integral = 0

        #valor normal é 10 e 20


    if d < 7 and e >= 23:
        ramo = 2                                 
        erro_anterior = 0   
        integral = 0
        motor_e.on_for_degrees(70,120, block= False)
        motor_d.on_for_degrees(70,120, block= True)
        sleep(0.05)
        t_giro = agora()
        while ir_e.reflected_light_intensity >= 20 and agora() - t_giro < 1.5:
            motor_e.on(55) 
            motor_d.on(-55) 

        if agora() - t_giro >= 1.5:
            motor_e.on_for_degrees(-55,240, block= False)
            motor_d.on_for_degrees(55,240, block= True)
            motor_e.on_for_degrees(-55,120, block= False)
            motor_d.on_for_degrees(-55,120, block= True)
            t_aj = agora()
            while agora() - t_aj <= 2:
                ae = ir_e.reflected_light_intensity
                ad = ir_d.reflected_light_intensity
                if ae < 20 and ad > 20:
                    motor_e.on(-30)
                    motor_d.on(30)
                elif ad < 20 and ae > 20:
                    motor_e.on(30)
                    motor_d.on(-30)
                else:
                    break
            pe0 = motor_e.position
            pd0 = motor_d.position
            t_reto = agora()
            while agora() - t_reto < 0.5:
                dif = (motor_e.position - pe0) - (motor_d.position - pd0)
                motor_e.on(max(-100, min(100, 50 - dif * 2)))
                motor_d.on(max(-100, min(100, 50 + dif * 2)))
            motor_e.off()
            motor_d.off()
        else:
            motor_e.on_for_degrees(-70,35, block= False)
            motor_d.on_for_degrees(70,35, block= True)


    elif e < 7 and d >= 23:
        ramo = 3                                 
        erro_anterior = 0
        integral = 0   
        motor_e.on_for_degrees(70,120, block= False)
        motor_d.on_for_degrees(70,120, block = True)
        sleep(0.05)
        t_giro = agora()
        while ir_d.reflected_light_intensity >= 20 and agora() - t_giro < 1.5:
            motor_e.on(-55) 
            motor_d.on(55) 

        if agora() - t_giro >= 1.5:
            motor_e.on_for_degrees(55,240, block= False)
            motor_d.on_for_degrees(-55,240, block= True)
            motor_e.on_for_degrees(-55,120, block= False)
            motor_d.on_for_degrees(-55,120, block= True)
            t_aj = agora()
            while agora() - t_aj <= 2:
                ae = ir_e.reflected_light_intensity
                ad = ir_d.reflected_light_intensity
                if ae < 20 and ad > 20:
                    motor_e.on(-30)
                    motor_d.on(30)
                elif ad < 20 and ae > 20:
                    motor_e.on(30)
                    motor_d.on(-30)
                else:
                    break
            pe0 = motor_e.position
            pd0 = motor_d.position
            t_reto = agora()
            while agora() - t_reto < 0.5:
                dif = (motor_e.position - pe0) - (motor_d.position - pd0)
                motor_e.on(max(-100, min(100, 50 - dif * 2)))
                motor_d.on(max(-100, min(100, 50 + dif * 2)))
            motor_e.off()
            motor_d.off()
        else:
            motor_e.on_for_degrees(70,35, block= False)
            motor_d.on_for_degrees(-70,35, block= True)


    else:
        e_calc = 100 - e
        d_calc = 100 - d
        linha_soma = e_calc + d_calc        

        if linha_soma > 0:
            posi = (-1 * e_calc + d_calc) / linha_soma
            erro = posi
            if e >= 30 and d >= 30:
                erro = 0
                integral = 0
            derivada = erro - erro_anterior            
            erro_anterior = erro       
            integral = max(-1,min(1, integral * 0.95 + erro))                
            correcao = erro * kp + derivada * kd + integral * ki       

            if abs(erro) > 0.8:
                vel_atual = 62
            else:
                vel_atual = vel

            mov_e = vel_atual + correcao
            mov_d = vel_atual - correcao

            mov_e = max(-100, min(100, mov_e))
            mov_d = max(-100, min(100, mov_d))

            motor_e.on(mov_e)
            motor_d.on(mov_d)

    if ramo > 1 or n_volta % 4 == 0:             
        registrar(e, d, ramo)                    

salvar()                                         