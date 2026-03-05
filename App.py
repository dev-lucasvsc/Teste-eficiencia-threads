import hashlib
import time
import multiprocessing

TARGET_HASH = "ca6ae33116b93e57b87810a27296fc36"
MAX_PASSWORD = 999999999

def worker(worker_id, total_workers, stop_flag, result_queue):
    """Busca Intercalada: Garante divisão perfeita de carga independente de onde a senha está."""
    loops = 0
    
    for pwd in range(worker_id, MAX_PASSWORD + 1, total_workers):
        loops += 1
        
        if loops % 50000 == 0 and stop_flag.value:
            return
            
        attempt_str = str(pwd).zfill(9)
        hash_result = hashlib.md5(attempt_str.encode('utf-8')).hexdigest()
        
        if hash_result == TARGET_HASH:
            stop_flag.value = True 
            result_queue.put(attempt_str) 
            return

def run_benchmark(num_workers):
    stop_flag = multiprocessing.Value('b', False)
    result_queue = multiprocessing.Queue()
    
    processes = []
    start_time = time.time()
    
    for i in range(num_workers):
        p = multiprocessing.Process(target=worker, args=(i, num_workers, stop_flag, result_queue))
        processes.append(p)
        p.start()
        
    for p in processes:
        p.join()
        
    end_time = time.time()
    duration = end_time - start_time
    
    senha_encontrada = "Não encontrada"
    if not result_queue.empty():
        senha_encontrada = result_queue.get()
        
    print(f"-> {num_workers:2d} thread(s) levou {duration:7.2f} segundos. (Senha: {senha_encontrada})")

if __name__ == '__main__':
    print("Iniciando Benchmark (MD5) - Modo Busca Intercalada...\n")
    print(f"- Alvo: {TARGET_HASH}")
    print("- Espaço: 9 dígitos\n")
    
    threads_to_test = [1, 2, 4, 8, 12]
    
    for workers in threads_to_test:
        run_benchmark(workers)
        time.sleep(2) 
    
    print("\nBenchmark finalizado!")